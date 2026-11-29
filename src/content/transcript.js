/**
 * transcript.js — YouTube's auto-generated transcript of the video presentation.
 *
 * `transcript.srt` is the caption file exactly as YouTube generated it (downloaded
 * by the author, 29 Nov 2026). It is NOT edited: misheard words ("anoid",
 * "hexofllorine", "<unk>" …) are YouTube's and stay as they are. The site shows
 * the cue text in order with its start time. tests/content.test.js checks the
 * file's SHA-256 so it cannot be changed by accident.
 */
import SRT from './transcript.srt?raw';

export const TRANSCRIPT_SRT = SRT;

/** Parse SubRip text into [{ index, start, end, text }]. Cue text is kept verbatim. */
export function parseSrt(srt) {
  return srt
    .replace(/\r\n/g, '\n')
    .split(/\n{2,}/)
    .map((block) => block.split('\n'))
    .filter((lines) => lines.length >= 3 && /-->/.test(lines[1]))
    .map((lines) => {
      const [start, end] = lines[1].split('-->').map((s) => s.trim());
      return { index: Number(lines[0]), start, end, text: lines.slice(2).join('\n') };
    });
}

/** "00:01:04,400" → "1:04". */
export const shortTime = (t) => {
  const [h, m, s] = t.split(',')[0].split(':').map(Number);
  return h ? `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}` : `${m}:${String(s).padStart(2, '0')}`;
};
