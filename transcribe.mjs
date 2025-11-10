import 'dotenv/config';
import fs from 'fs';
import path from 'path';
import axios from 'axios';
import ytdl from 'ytdl-core';

const YT_API_KEY = process.env.YT_API_KEY;
const CHANNEL_ID = process.env.CHANNEL_ID;
const MAX_VIDEOS = Number(process.env.MAX_VIDEOS || '0');

if (!YT_API_KEY || !CHANNEL_ID) {
  console.error('Missing YT_API_KEY or CHANNEL_ID in .env');
  process.exit(1);
}

async function listChannelVideoIds() {
  const ids = [];
  let pageToken;

  console.log('Fetching videos for channel', CHANNEL_ID);

  while (true) {
    const { data } = await axios.get(
      'https://www.googleapis.com/youtube/v3/search',
      {
        params: {
          key: YT_API_KEY,
          channelId: CHANNEL_ID,
          part: 'id,snippet',
          maxResults: 50,
          order: 'date',
          type: 'video',
          pageToken
        }
      }
    );

    for (const item of data.items) {
      if (item.id?.videoId) {
        ids.push({
          id: item.id.videoId,
          title: item.snippet?.title || '(no title)'
        });
      }
    }

    pageToken = data.nextPageToken;
    if (!pageToken) break;
    if (MAX_VIDEOS && ids.length >= MAX_VIDEOS) break;
  }

  return MAX_VIDEOS ? ids.slice(0, MAX_VIDEOS) : ids;
}

async function downloadAudio(videoId, title) {
  const url = `https://www.youtube.com/watch?v=${videoId}`;
  const outDir = 'tmp';
  fs.mkdirSync(outDir, { recursive: true });
  const outPath = path.join(outDir, `${videoId}.mp3`);

  if (fs.existsSync(outPath)) {
    console.log(`  • Audio already exists for ${videoId}, skipping`);
    return outPath;
  }

  console.log(`  ↓ Downloading audio for ${videoId} – ${title}`);
  return new Promise((resolve, reject) => {
    const stream = ytdl(url, { quality: 'highestaudio', filter: 'audioonly' })
      .on('error', reject)
      .pipe(fs.createWriteStream(outPath));

    stream.on('finish', () => resolve(outPath));
    stream.on('error', reject);
  });
}

async function main() {
  const videos = await listChannelVideoIds();
  console.log(`Found ${videos.length} videos`);

  let i = 0;
  for (const { id, title } of videos) {
    i++;
    console.log(`\n[${i}/${videos.length}] ${id} – ${title}`);

    try {
      await downloadAudio(id, title);
    } catch (err) {
      console.error('  ⚠️ Error downloading', id, err.message);
    }

    await new Promise(r => setTimeout(r, 500)); // be nice to YouTube
  }

  console.log('\nDone downloading audio. Next step: run Whisper on tmp/*.mp3');
}

main().catch(err => {
  console.error('Fatal error:', err);
  process.exit(1);
});
