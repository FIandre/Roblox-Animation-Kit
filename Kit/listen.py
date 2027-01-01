"""Inspect a short local audio window in memory. No playback, capture or remote input."""
import argparse
from array import array
import io
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import wave

RATE = 24000
BLOCK = RATE // 100  # 10 ms
TYPES = {'.mp4', '.m4v', '.mov', '.mkv', '.webm', '.wav', '.flac', '.ogg', '.m4a', '.mp3', '.aac', '.opus'}
FORMATS = 'mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,wav,flac,ogg,mp3,aac'


def local(source):
    raw = str(source)
    if '://' in raw or raw.startswith(('\\\\', '//', 'pipe:', 'file:', '-')):
        raise ValueError('Give a local clip file. URLs, devices and streams are unsupported.')
    file = Path(raw).expanduser()
    if file.suffix.lower() not in TYPES or not file.is_file():
        raise ValueError('Select an existing video or audio file, such as MP4, WebM or WAV.')
    file = file.resolve()
    if str(file).startswith(('\\\\', '//')) or file.suffix.lower() not in TYPES:
        raise ValueError('Use a local media file.')
    return file


def source_window(start, end):
    if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end and end-start < 61 and BLOCK <= round((end-start)*RATE) <= RATE*60):
        raise ValueError('Use a window of 0.01 to 60 seconds. Times refer to the local file.')


def decode(source, start, end, ffmpeg=None):
    source_window(start, end)
    p = local(source)
    exe = shutil.which(str(ffmpeg or 'ffmpeg'))
    if not exe and not ffmpeg:
        try:
            from imageio_ffmpeg import get_ffmpeg_exe
            exe = get_ffmpeg_exe()
        except (ImportError, RuntimeError, OSError):
            exe = None
    if not exe:
        raise ValueError('FFmpeg is needed. Give its executable path with --ffmpeg.')
    # Seek on output to preserve decoder priming and skip samples on AAC sources.
    # Only a file on disk goes in. Only an in-memory PCM pipe comes out.
    cmd = [exe, '-hide_banner', '-nostdin', '-v', 'error', '-protocol_whitelist', 'file',
           '-format_whitelist', FORMATS, '-i', str(p), '-ss', f'{start:.8f}', '-t', f'{end-start:.8f}',
           '-map', '0:a:0', '-vn', '-sn', '-dn', '-ac', '2', '-ar', str(RATE), '-f', 's16le', 'pipe:1']
    try:
        run = subprocess.run(cmd, capture_output=True, timeout=40, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as ex:
        raise ValueError('Could not run the local FFmpeg decoder.') from ex
    if run.returncode:
        if b'matches no streams' in run.stderr:
            raise ValueError('This file has no accessible audio track.')
        raise ValueError('The audio could not be decoded. Check the local media format.')
    frames = len(run.stdout) // 4
    if frames < BLOCK or frames < round((end-start)*RATE) - 2:
        raise ValueError('The audio ends before this window. Use the clip clock, e.g. 0 to 4 for an excerpt.')
    return run.stdout[:4*round((end-start)*RATE)]


def audition_bytes(pcm):
    """For a model that accepts audio in memory. No player, speaker or file."""
    out = io.BytesIO()
    with wave.open(out, 'wb') as f:
        f.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        f.writeframes(pcm)
    return out.getvalue()


def db(x):
    return round(max(-100., 20 * math.log10(max(1e-6, x) / 32768)), 1)


def measure(pcm, start=0):
    if len(pcm)%4 or len(pcm)<4*BLOCK:
        raise ValueError('Expected at least 10 ms of stereo s16le.')
    s = array('h', pcm)
    if sys.byteorder=='big':
        s.byteswap()
    levels, difference = [], []
    left = right = cross = 0
    for i in range(0, len(s), BLOCK*2):
        block = s[i:i+2*BLOCK]
        a, b = block[::2], block[1::2]
        la = sum(x*x for x in a)
        rb = sum(y*y for y in b)
        left += la
        right += rb
        cross += sum(x*y for x,y in zip(a,b))
        levels.append(db(math.sqrt((la+rb)/len(block))))
        difference.append(db(math.sqrt(sum((x-y)**2 for x,y in zip(block, block[2:]))/max(1,len(block)-2))))
    # Detect rises above the preceding local bed. No pitch, hit or source identity is inferred.
    peaks = []
    for i in range(1, len(levels)):
        baseline = levels[max(0,i-8):i]
        delta = levels[i] - sum(baseline)/len(baseline)
        sharp = difference[i] - max(difference[max(0,i-4):i])
        if levels[i] < -63 or (delta < 5 and sharp < 8):
            continue
        if i>1 and levels[i] <= levels[i-1] and sharp < 8:
            continue
        score = max(delta, sharp*.75)
        if peaks and i - peaks[-1][0] < 5:
            if peaks[-1][1] < score:
                peaks[-1] = (i,score)
        else:
            peaks.append((i,score))
    length = len(s)//2
    rms = db(math.sqrt((left+right)/(2*length)))
    mono = db(math.sqrt(max(0,left+right+2*cross)/(4*length)))
    return {
        'evidence': 'Local mixed track measured. Confirm events by ear. Peaks can also be speech or music.',
        'start_s': start, 'seconds': round(length/RATE,5),
        'peak_dbfs': db(max(map(abs,s))), 'rms_dbfs': rms, 'mono_change_db': round(mono-rms,1),
        'digital_silence': left+right==0,
        'candidate_changes_s': [round(start+i*.01,3) for i,_ in peaks],
    }


def matching(folder, url_id):
    src = Path(folder)
    if not src.is_dir() or not url_id:
        return []
    return sorted(p for p in src.iterdir() if not p.is_symlink() and p.is_file() and p.suffix.lower() in TYPES and url_id in p.stem)


def arguments(parser):
    parser.add_argument('source',help='Local video or audio file on this computer')
    parser.add_argument('--start',type=float,default=0.,help='Seconds into the file')
    parser.add_argument('--end',type=float,required=True,help='End in seconds, exclusive')
    parser.add_argument('--ffmpeg',help='Path to the FFmpeg decoder if absent from PATH')


def command(a):
    try:
        print(json.dumps(measure(decode(a.source,a.start,a.end,a.ffmpeg),a.start),indent=2))
    except ValueError as exc:
        raise SystemExit(f'Audio review: {exc}') from None


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    arguments(parser)
    command(parser.parse_args())
