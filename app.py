import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Neon Maze Run", page_icon="🕹️", layout="centered")

GAME = r"""
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 8px;
    color: #eef4ff;
    background: transparent;
    font-family: system-ui, -apple-system, Segoe UI, sans-serif;
  }
  #shell {
    max-width: 520px;
    margin: 0 auto;
    overflow: hidden;
    border: 1px solid rgba(115, 190, 255, .28);
    border-radius: 20px;
    background: radial-gradient(ellipse at 50% 20%, #17254b, #080d1c 72%);
    box-shadow: 0 16px 55px rgba(0,0,0,.4);
  }
  #top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    padding: 12px 14px;
  }
  #brand { font-size: 13px; font-weight: 900; letter-spacing: .12em; }
  #hud { color: #a9bad8; font-size: 11px; text-align: center; line-height: 1.6; }
  #hud strong { color: #fff; font-size: 14px; }
  button {
    border: 1px solid rgba(180,205,255,.28);
    border-radius: 999px;
    background: rgba(255,255,255,.07);
    color: #eef4ff;
    font-weight: 700;
    cursor: pointer;
    touch-action: manipulation;
  }
  #sound { padding: 7px 10px; font-size: 11px; }
  #board-wrap { position: relative; padding: 0 8px; }
  canvas {
    display: block;
    width: 100%;
    height: auto;
    border-radius: 12px;
    background: #070b18;
    image-rendering: pixelated;
  }
  #overlay {
    position: absolute;
    inset: 0 8px;
    display: grid;
    place-items: center;
    padding: 20px;
    text-align: center;
    border-radius: 12px;
    background: rgba(5,8,20,.78);
    backdrop-filter: blur(4px);
  }
  #overlay.hidden { display: none; }
  #card { max-width: 320px; }
  #tag { color: #73eaff; font-size: 11px; letter-spacing: .2em; font-weight: 800; }
  h2 { margin: 8px 0; font-size: 30px; letter-spacing: -.04em; }
  #message { color: #c2cde1; font-size: 13px; line-height: 1.55; }
  #start {
    margin-top: 16px;
    padding: 11px 22px;
    border: 0;
    color: #07101f;
    background: linear-gradient(100deg, #72edff, #ffe16b);
    box-shadow: 0 0 24px rgba(100,220,255,.25);
  }
  #controls {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 12px 14px 14px;
  }
  #dpad {
    display: grid;
    grid-template-columns: repeat(3, 38px);
    grid-template-rows: repeat(2, 34px);
    gap: 4px;
  }
  .dir { font-size: 16px; }
  #up { grid-column: 2; grid-row: 1; }
  #left { grid-column: 1; grid-row: 2; }
  #down { grid-column: 2; grid-row: 2; }
  #right { grid-column: 3; grid-row: 2; }
  #jump {
    padding: 12px 17px;
    border: 0;
    color: #151020;
    background: linear-gradient(100deg, #ffcf65, #ff8c77);
  }
  #note { color: #8394b2; font-size: 10px; text-align: center; padding-bottom: 12px; }
</style>
</head>
<body>
<div id="shell">
  <div id="top">
    <div id="brand">✦ NEON MAZE RUN</div>
    <div id="hud">
      SCORE <strong id="score">0</strong> · BEST <strong id="best">0</strong><br>
      LEVEL <strong id="level">1</strong> · LIVES <strong id="lives">3</strong>
    </div>
    <button id="sound" type="button">♫ On</button>
  </div>

  <div id="board-wrap">
    <canvas id="game"></canvas>
    <div id="overlay">
      <div id="card">
        <div id="tag">ORIGINAL ARCADE ADVENTURE</div>
        <h2 id="heading">Neon Maze Run</h2>
        <div id="message">
          Explore the maze, gather the glowing dots, and outsmart the chaser bots.
          Use JUMP to dash past danger.
        </div>
        <button id="start" type="button">Start game</button>
      </div>
    </div>
  </div>

  <div id="controls">
    <div id="dpad">
      <button class="dir" id="up" data-dir="up">▲</button>
      <button class="dir" id="left" data-dir="left">◀</button>
      <button class="dir" id="down" data-dir="down">▼</button>
      <button class="dir" id="right" data-dir="right">▶</button>
    </div>
    <button id="jump" type="button">JUMP ✦</button>
  </div>
  <div id="note">Arrow keys / WASD to move · SPACE to jump · Touch controls supported</div>
</div>

<script>
(() => {
  const COLS = 19, ROWS = 15, TILE = 24;
  const W = COLS * TILE, H = ROWS * TILE, TAU = Math.PI * 2;
  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  canvas.width = W;
  canvas.height = H;

  const scoreEl = document.getElementById("score");
  const bestEl = document.getElementById("best");
  const livesEl = document.getElementById("lives");
  const levelEl = document.getElementById("level");
  const overlay = document.getElementById("overlay");
  const heading = document.getElementById("heading");
  const message = document.getElementById("message");
  const startButton = document.getElementById("start");
  const soundButton = document.getElementById("sound");

  const DIRS = {
    up:    {x: 0, y: -1},
    down:  {x: 0, y: 1},
    left:  {x: -1, y: 0},
    right: {x: 1, y: 0}
  };
  const keys = {
    "ArrowUp": "up", "w": "up",
    "ArrowDown": "down", "s": "down",
    "ArrowLeft": "left", "a": "left",
    "ArrowRight": "right", "d": "right"
  };

  let state = "ready";
  let maze, openCells, dots, powerDots, player, enemies, enemyHomes;
  let score = 0, best = 0, lives = 3, level = 1;
  let direction = "right", queuedDirection = "right";
  let moveTimer = 0, enemyTimer = 0, fruitTimer = 0;
  let fruit = null, scaredUntil = 0, shieldUntil = 0;
  let lastTime = 0, musicTimer = null, audioCtx = null, master = null;
  let muted = false, musicStep = 0;

  try {
    best = Number(localStorage.getItem("neonMazeBest") || 0);
  } catch (_) {}
  bestEl.textContent = best;

  const keyOf = (x, y) => `${x},${y}`;
  const same = (a, b) => a.x === b.x && a.y === b.y;
  const inside = (x, y) => x > 0 && y > 0 && x < COLS - 1 && y < ROWS - 1;

  function buildMaze() {
    const grid = Array.from({length: ROWS}, () => Array(COLS).fill(1));
    const stack = [[1, 1]];
    grid[1][1] = 0;

    while (stack.length) {
      const [x, y] = stack[stack.length - 1];
      const options = [[2,0],[-2,0],[0,2],[0,-2]]
        .map(([dx,dy]) => [x+dx,y+dy])
        .filter(([nx,ny]) => inside(nx,ny) && grid[ny][nx] === 1);

      if (!options.length) {
        stack.pop();
        continue;
      }

      const [nx, ny] = options[Math.floor(Math.random() * options.length)];
      grid[(y+ny)/2][(x+nx)/2] = 0;
      grid[ny][nx] = 0;
      stack.push([nx, ny]);
    }

    // Add a few passages to create loops in the maze.
    for (let y = 1; y < ROWS-1; y++) {
      for (let x = 1; x < COLS-1; x++) {
        if (grid[y][x] !== 1) continue;
        const horizontal = grid[y][x-1] === 0 && grid[y][x+1] === 0;
        const vertical = grid[y-1][x] === 0 && grid[y+1][x] === 0;
        if ((horizontal || vertical) && Math.random() < .16) grid[y][x] = 0;
      }
    }

    maze = grid;
    openCells = [];

    for (let y = 1; y < ROWS-1; y++) {
      for (let x = 1; x < COLS-1; x++) {
        if (maze[y][x] === 0) openCells.push({x, y});
      }
    }

    const start = {x:1, y:1};
    enemyHomes = [start];

    while (enemyHomes.length < 4) {
      let choice = null;
      let bestDistance = -1;

      for (const cell of openCells) {
        if (enemyHomes.some(home => same(home, cell))) continue;
        const distance = Math.min(...enemyHomes.map(home =>
          Math.abs(home.x-cell.x) + Math.abs(home.y-cell.y)
        ));
        if (distance > bestDistance) {
          bestDistance = distance;
          choice = cell;
        }
      }

      if (!choice) break;
      enemyHomes.push({x:choice.x, y:choice.y});
    }

    dots = new Set(openCells.map(c => keyOf(c.x,c.y)));
    enemyHomes.forEach(home => dots.delete(keyOf(home.x,home.y)));
    dots.delete(keyOf(start.x,start.y));

    powerDots = new Set();
    const candidates = openCells
      .filter(c => !enemyHomes.some(h => same(h,c)) && !same(start,c))
      .sort((a,b) =>
        (Math.abs(b.x-start.x)+Math.abs(b.y-start.y)) -
        (Math.abs(a.x-start.x)+Math.abs(a.y-start.y))
      );

    [0, Math.floor(candidates.length/3), Math.floor(candidates.length*2/3)]
      .forEach(i => {
        if (candidates[i]) powerDots.add(keyOf(candidates[i].x,candidates[i].y));
      });

    player = {x:1, y:1};
    enemies = enemyHomes.slice(1).map((home, i) => ({
      x: home.x,
      y: home.y,
      home: {...home},
      color: ["#ff668e","#b58aff","#ffad5c"][i]
    }));
    fruit = null;
    fruitTimer = 0;
  }

  function cellOpen(x, y) {
    return inside(x,y) && maze[y][x] === 0;
  }

  function startAudio() {
    try {
      if (!audioCtx) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (!AudioContext) return;

        audioCtx = new AudioContext();
        master = audioCtx.createGain();
        master.gain.value = muted ? 0 : .55;
        master.connect(audioCtx.destination);
      }
      if (audioCtx.state === "suspended") audioCtx.resume();
    } catch (_) {}
  }

  function beep(freq, duration=.12, volume=.12, wave="square", slide=0) {
    if (!audioCtx || !master || muted) return;

    try {
      const now = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();

      osc.type = wave;
      osc.frequency.setValueAtTime(freq, now);
      if (slide) {
        osc.frequency.exponentialRampToValueAtTime(
          Math.max(30, freq+slide), now+duration
        );
      }

      gain.gain.setValueAtTime(.0001, now);
      gain.gain.exponentialRampToValueAtTime(volume, now+.012);
      gain.gain.exponentialRampToValueAtTime(.0001, now+duration);
      osc.connect(gain);
      gain.connect(master);
      osc.start(now);
      osc.stop(now+duration+.02);
    } catch (_) {}
  }

  function startMusic() {
    if (musicTimer) clearInterval(musicTimer);
    musicStep = 0;
    const melody = [
      659,784,988,784,880,1047,880,784,
      659,784,880,1175,1047,880,784,659
    ];

    musicTimer = setInterval(() => {
      if (state !== "running" || muted) return;
      beep(melody[musicStep % melody.length], .13, .045, "square");
      if (musicStep % 4 === 0) {
        beep([131,165,196,147][Math.floor(musicStep/4)%4], .22, .055, "triangle");
      }
      musicStep++;
    }, 170);
  }

  soundButton.addEventListener("click", () => {
    muted = !muted;
    if (!muted) startAudio();
    if (master && audioCtx) {
      master.gain.setTargetAtTime(muted ? 0 : .55, audioCtx.currentTime, .04);
    }
    soundButton.textContent = muted ? "♫ Off" : "♫ On";
  });

  function showOverlay(title, text, button) {
    heading.textContent = title;
    message.innerHTML = text;
    startButton.textContent = button;
    overlay.classList.remove("hidden");
  }

  function startGame(nextLevel=1, reset=true) {
    startAudio();
    if (reset) {
      score = 0;
      lives = 3;
    }

    level = nextLevel;
    buildMaze();
    direction = queuedDirection = "right";
    moveTimer = enemyTimer = 0;
    scaredUntil = shieldUntil = 0;
    scoreEl.textContent = score;
    livesEl.textContent = lives;
    levelEl.textContent = level;
    state = "running";
    overlay.classList.add("hidden");
    startMusic();
  }

  startButton.addEventListener("click", () => {
    if (state === "win") startGame(level+1, false);
    else startGame(1, true);
  });

  function saveBest() {
    if (score > best) {
      best = score;
      bestEl.textContent = best;
      try {
        localStorage.setItem("neonMazeBest", String(best));
      } catch (_) {}
    }
  }

  function collectAt(x, y) {
    const key = keyOf(x,y);

    if (dots.delete(key)) {
      score += 10;
      beep(740, .08, .08, "square", 160);
    }

    if (powerDots.delete(key)) {
      score += 50;
      scaredUntil = performance.now() + 6500;
      beep(420, .38, .12, "triangle", 620);
    }

    if (fruit && fruit.x === x && fruit.y === y) {
      score += 100;
      fruit = null;
      beep(880, .28, .13, "triangle", 480);
    }

    scoreEl.textContent = score;

    if (dots.size === 0) {
      state = "win";
      if (musicTimer) clearInterval(musicTimer);
      saveBest();
      showOverlay(
        "Maze cleared!",
        `Score: <strong>${score}</strong><br>Ready for level ${level+1}?`,
        "Next level"
      );
    }
  }

  function movePlayer() {
    let dir = DIRS[queuedDirection];

    if (cellOpen(player.x+dir.x, player.y+dir.y)) {
      direction = queuedDirection;
    } else {
      dir = DIRS[direction];
      if (!cellOpen(player.x+dir.x, player.y+dir.y)) return;
    }

    const step = DIRS[direction];
    player.x += step.x;
    player.y += step.y;
    collectAt(player.x, player.y);
    checkCollisions();
  }

  function jump() {
    if (state !== "running") return;

    const d = DIRS[direction];
    const mid = {x:player.x+d.x, y:player.y+d.y};
    const landing = {x:player.x+2*d.x, y:player.y+2*d.y};

    if (cellOpen(landing.x, landing.y) && cellOpen(mid.x, mid.y)) {
      player = landing;
      shieldUntil = performance.now() + 850;
      collectAt(mid.x, mid.y);
      collectAt(player.x, player.y);
      beep(300, .18, .1, "triangle", 520);
      checkCollisions();
    } else {
      beep(170, .08, .04, "square");
    }
  }

  document.getElementById("jump").addEventListener("click", jump);

  document.querySelectorAll("[data-dir]").forEach(button => {
    button.addEventListener("pointerdown", event => {
      event.preventDefault();
      queuedDirection = button.dataset.dir;
    });
  });

  window.addEventListener("keydown", event => {
    const key = keys[event.key] || keys[event.key.toLowerCase()];
    if (key) {
      event.preventDefault();
      queuedDirection = key;
    }
    if (event.code === "Space") {
      event.preventDefault();
      jump();
    }
  });

  function distanceMap() {
    const dist = Array.from({length:ROWS}, () => Array(COLS).fill(Infinity));
    const queue = [player];
    dist[player.y][player.x] = 0;

    for (let i=0; i<queue.length; i++) {
      const p = queue[i];
      for (const d of Object.values(DIRS)) {
        const x=p.x+d.x, y=p.y+d.y;
        if (cellOpen(x,y) && dist[y][x] === Infinity) {
          dist[y][x] = dist[p.y][p.x] + 1;
          queue.push({x,y});
        }
      }
    }
    return dist;
  }

  function moveEnemies() {
    const dist = distanceMap();
    const frightened = performance.now() < scaredUntil;

    for (const enemy of enemies) {
      const options = Object.values(DIRS)
        .map(d => ({x:enemy.x+d.x, y:enemy.y+d.y}))
        .filter(p => cellOpen(p.x,p.y));

      if (!options.length) continue;

      options.sort((a,b) =>
        frightened
          ? dist[b.y][b.x]-dist[a.y][a.x]
          : dist[a.y][a.x]-dist[b.y][b.x]
      );

      enemy.x = options[0].x;
      enemy.y = options[0].y;
    }
    checkCollisions();
  }

  function checkCollisions() {
    const now = performance.now();

    for (const enemy of enemies) {
      if (!same(player, enemy)) continue;

      if (now < scaredUntil) {
        score += 200;
        scoreEl.textContent = score;
        enemy.x = enemy.home.x;
        enemy.y = enemy.home.y;
        beep(980, .22, .12, "triangle", 300);
      } else if (now > shieldUntil) {
        lives--;
        livesEl.textContent = lives;
        beep(180, .35, .15, "sawtooth", -100);

        if (lives <= 0) {
          state = "over";
          if (musicTimer) clearInterval(musicTimer);
          saveBest();
          showOverlay(
            "Game over",
            `Final score: <strong>${score}</strong><br>Best score: <strong>${best}</strong>`,
            "Play again"
          );
        } else {
          player = {x:1, y:1};
          enemies.forEach(e => {
            e.x = e.home.x;
            e.y = e.home.y;
          });
          shieldUntil = now + 1400;
        }
        return;
      }
    }
  }

  function maybeSpawnFruit(dt) {
    if (fruit) {
      fruit.time -= dt;
      if (fruit.time <= 0) fruit = null;
      return;
    }

    fruitTimer += dt;
    if (fruitTimer > 12) {
      fruitTimer = 0;
      const options = openCells.filter(c =>
        !same(c,player) && !enemies.some(e => same(c,e))
      );

      if (options.length) {
        const c = options[Math.floor(Math.random()*options.length)];
        fruit = {x:c.x, y:c.y, time:6};
      }
    }
  }

  function update(dt) {
    moveTimer += dt;
    if (moveTimer > .12) {
      moveTimer = 0;
      movePlayer();
    }

    enemyTimer += dt;
    const enemyDelay = Math.max(.22, .46 - level*.025);
    if (enemyTimer > enemyDelay) {
      enemyTimer = 0;
      moveEnemies();
    }

    maybeSpawnFruit(dt);
  }

  function drawMaze() {
    ctx.fillStyle = "#070b18";
    ctx.fillRect(0,0,W,H);

    for (let y=0; y<ROWS; y++) {
      for (let x=0; x<COLS; x++) {
        const px=x*TILE, py=y*TILE;

        if (maze[y][x] === 1) {
          ctx.fillStyle = "#101b3a";
          ctx.fillRect(px+1,py+1,TILE-2,TILE-2);
          ctx.strokeStyle = "#315d9c";
          ctx.lineWidth = 1.4;
          ctx.strokeRect(px+3,py+3,TILE-6,TILE-6);
          ctx.fillStyle = "rgba(102,188,255,.08)";
          ctx.fillRect(px+4,py+4,TILE-8,3);
        } else {
          const key=keyOf(x,y);

          if (powerDots.has(key)) {
            ctx.save();
            ctx.shadowColor="#ffe06b";
            ctx.shadowBlur=14;
            ctx.fillStyle="#fff0a0";
            ctx.beginPath();
            ctx.arc(px+TILE/2,py+TILE/2,5,0,TAU);
            ctx.fill();
            ctx.restore();
          } else if (dots.has(key)) {
            ctx.fillStyle="#c7e9ff";
            ctx.beginPath();
            ctx.arc(px+TILE/2,py+TILE/2,2.1,0,TAU);
            ctx.fill();
          }
        }
      }
    }

    if (fruit) {
      const x=fruit.x*TILE+TILE/2, y=fruit.y*TILE+TILE/2;
      ctx.save();
      ctx.shadowColor="#ff668e";
      ctx.shadowBlur=14;
      ctx.fillStyle="#ff5c82";
      ctx.beginPath();
      ctx.arc(x,y,7,0,TAU);
      ctx.fill();
      ctx.fillStyle="#85f28b";
      ctx.fillRect(x+1,y-10,3,5);
      ctx.restore();
    }
  }

  function drawHero(time) {
    const bob = state==="running" ? Math.sin(time*.018)*1.5 : 0;
    const x=player.x*TILE+TILE/2, y=player.y*TILE+TILE/2+bob;
    const invulnerable = performance.now() < shieldUntil;

    ctx.save();
    ctx.shadowColor = invulnerable ? "#8cfaff" : "#ffd45c";
    ctx.shadowBlur = 17;
    ctx.fillStyle = invulnerable ? "#a3faff" : "#ffcf55";
    ctx.beginPath();
    ctx.arc(x,y,8.5,0,TAU);
    ctx.fill();
    ctx.shadowBlur=0;
    ctx.fillStyle="#17213d";
    ctx.beginPath();
    ctx.arc(x+2,y-2,1.5,0,TAU);
    ctx.arc(x+5,y-2,1.5,0,TAU);
    ctx.fill();
    ctx.fillStyle="#ff7a66";
    ctx.fillRect(x-6,y+6,5,3);
    ctx.fillRect(x+2,y+6,5,3);
    ctx.restore();
  }

  function drawEnemy(enemy, time) {
    const x=enemy.x*TILE+TILE/2, y=enemy.y*TILE+TILE/2;
    const scared=performance.now()<scaredUntil;
    const bob=Math.sin(time*.012+enemy.x)*1.1;

    ctx.save();
    ctx.shadowColor=scared ? "#62dfff" : enemy.color;
    ctx.shadowBlur=13;
    ctx.fillStyle=scared ? "#58aaff" : enemy.color;
    ctx.beginPath();
    ctx.roundRect(x-8,y-7+bob,16,15,6);
    ctx.fill();
    ctx.shadowBlur=0;
    ctx.fillStyle="#fff";
    ctx.beginPath();
    ctx.arc(x-3,y-1+bob,2.3,0,TAU);
    ctx.arc(x+3,y-1+bob,2.3,0,TAU);
    ctx.fill();
    ctx.fillStyle="#13213c";
    ctx.beginPath();
    ctx.arc(x-2,y-1+bob,1,0,TAU);
    ctx.arc(x+4,y-1+bob,1,0,TAU);
    ctx.fill();
    ctx.restore();
  }

  function draw(time) {
    if (!maze) return;
    drawMaze();
    enemies.forEach(enemy => drawEnemy(enemy,time));
    drawHero(time);
  }

  function frame(time) {
    const dt=Math.min((time-(lastTime||time))/1000,.05);
    lastTime=time;
    if (state==="running") update(dt);
    draw(time);
    requestAnimationFrame(frame);
  }

  buildMaze();
  requestAnimationFrame(frame);
})();
</script>
</body>
</html>
"""

st.title("🕹️ Neon Maze Run")
st.caption("Collect the glowing dots, dodge the chaser bots, and jump past danger.")
components.html(GAME, height=610, scrolling=False)
