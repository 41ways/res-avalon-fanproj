// 시험용: 방 목록을 지켜보다가 사람이 새 공개 방을 열면 봇을 앉혀 바로 판을 해 볼 수 있게 한다.
//   node test/autofill.js [봇 수=5] [주소=ws://localhost:8870/ws] [느리게 ms=2500]
// 봇은 test/bots.js 그대로. 방장은 방을 연 사람이 그대로라 판 시작도 그 사람이 누른다.
import WebSocket from 'ws';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const [N = 5, url = 'ws://localhost:8870/ws', slow = 2500] = process.argv.slice(2);
const BOTS = new Set(['도윤', '서연', '하준', '지우', '민서', '예준', '수아', '시우', '하린']);
const here = path.dirname(fileURLToPath(import.meta.url));
const filled = new Set();
const ws = new WebSocket(url);
ws.on('open', () => { ws.send(JSON.stringify({ t: 'rooms' })); console.log('방 목록을 지켜보는 중 · 새 공개 방이 열리면 봇', N, '명을 앉힙니다'); });
ws.on('message', d => {
  const m = JSON.parse(String(d)); if (m.t !== 'rooms') return;
  for (const r of m.list) {
    if (!r.code || r.state !== 'wait' || filled.has(r.code) || BOTS.has(r.host) || r.n > 1) continue;
    filled.add(r.code);
    const k = Math.min(+N, r.max - r.n);
    console.log(`${r.code} (${r.host}의 방)에 봇 ${k}명`);
    spawn(process.execPath, [path.join(here, 'bots.js'), r.code, String(k), url, String(slow)], { stdio: 'inherit' });
  }
});
ws.on('close', () => { console.log('서버 연결 끊김'); process.exit(0); });
