/**
 * video.js — the YouTube presentation and its transcript.
 *
 * When the video is on YouTube, set youtubeId to the 11-character id from its
 * URL (youtube.com/watch?v=<id>) and give it a title. Paste YouTube's
 * auto-generated transcript into autoTranscript EXACTLY as YouTube shows it
 * (do not edit or correct it). Until then the site shows clearly labelled
 * empty slots — never a made-up link or transcript.
 */
import { TRANSCRIPT_SRT } from './transcript.js';

export const VIDEO = {
  youtubeId: 'xwVquPQwv8U', // https://youtu.be/xwVquPQwv8U
  title: null,
  recordedOn: null,
  /** YouTube's auto-generated transcript, verbatim (see transcript.js / transcript.srt). */
  autoTranscript: TRANSCRIPT_SRT,
};
