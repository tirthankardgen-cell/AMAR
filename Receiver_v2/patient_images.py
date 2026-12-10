"""Move a patient-bound image original from the receiver inbox to Firebase Storage."""
import base64
import hashlib
from pathlib import Path
import re
import uuid


def image_job(message):
    reading = message['reading']
    capture = reading.get('module2')
    if not isinstance(capture, dict) or capture.get('kind') != 'image':
        return None
    data, key = capture.get('data', {}), message['request_id']
    if not isinstance(data, dict) or not isinstance(data.get('category', ''), str):
        raise ValueError('Invalid image manifest')
    if str(uuid.UUID(key)) != key or capture.get('event_id') != key or capture.get('captured_at') != reading.get('timestamp'):
        raise ValueError('Image event differs from its capture')
    size, digest = data.get('size'), data.get('sha256')
    if type(size) is not int or not 0 < size <= 16 * 1024 * 1024 or not re.fullmatch('[0-9a-f]{64}', str(digest)):
        raise ValueError('Invalid image size or checksum')
    category = data.get('category', '')
    kinds = {'Prescription':'prescription', 'Injury photograph':'injury', 'Patient portrait':'portrait'}
    kind = data.get('image_kind', kinds.get(category, 'image'))
    caption = data.get('caption') or (category if kind == 'image' else '')
    if kind not in ('portrait', 'prescription', 'injury', 'image') or not isinstance(caption, str) or len(caption) > 200:
        raise ValueError('Invalid image description')
    inline = capture.get('original_base64')
    if inline is not None and (size > 4096 or not isinstance(inline, str) or len(inline) != 4*((size+2)//3)):
        raise ValueError('Invalid inline image')
    return dict(id=key, patient=message['patient']['patient_id'], session=message['monitoring_session_id'],
                captured=reading['timestamp'], operator=reading.get('operator', ''), kind=kind, caption=caption,
                size=size, digest=digest, inline=inline)


def original(job, inbox):
    if job['inline'] is not None:
        body = base64.b64decode(job['inline'], validate=True)
    else:
        path = Path(inbox)/(job['id']+'-'+job['digest']+'.blob')
        if path.is_symlink() or not path.is_file() or path.stat().st_size != job['size']:
            raise OSError('Waiting for the original image in the receiver inbox')
        with path.open('rb') as stream:
            body = stream.read(job['size']+1)
    if len(body) != job['size'] or hashlib.sha256(body).hexdigest() != job['digest']:
        raise ValueError('Image original differs from its manifest')
    if body.startswith(b'\xff\xd8\xff'):
        return body, 'image/jpeg'
    if body.startswith(b'\x89PNG\r\n\x1a\n'):
        return body, 'image/png'
    if body.startswith(b'RIFF') and body[8:12] == b'WEBP':
        return body, 'image/webp'
    raise ValueError('Unsupported image format')


def upload_original(job, inbox, bucket, patient_open, timeout):
    from google.api_core.exceptions import PreconditionFailed
    if not patient_open():
        return
    name = 'patients/'+job['patient']+'/images/device-'+job['id']
    blob = bucket.blob(name)
    body, content_type = original(job, inbox)
    blob.metadata = dict(kind=job['kind'], session_id=job['session'], captured_at=job['captured'],
                         operator=job['operator'], caption=job['caption'], sha256=job['digest'],
                         firebaseStorageDownloadTokens=str(uuid.uuid4()))
    blob.cache_control = 'private, no-store'
    try:
        blob.upload_from_string(body, content_type=content_type, if_generation_match=0, timeout=timeout, retry=None)
    except PreconditionFailed:
        blob.reload(timeout=timeout, retry=None)
        if (blob.metadata or {}).get('sha256') != job['digest']:
            raise ValueError('Storage image conflicts with its capture')
    if not patient_open():
        blob.delete(if_generation_match=blob.generation, timeout=timeout, retry=None)
