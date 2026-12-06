"""Records the README demo and screenshots in a headless Tern, styled by this plugin's own css/ files.

Needs tern and ffmpeg on PATH. Writes assets/readme/demo.gif and the layout PNGs, and the demo as an MP4 to --mp4.

	python scripts/demo.py [--mp4 PATH] [--font PATH]
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "readme"
FONTS = {
	"win32": "C:/Windows/Fonts/seguisb.ttf",
	"darwin": "/System/Library/Fonts/Supplemental/Arial.ttf",
	"linux": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
}
# Window sizes, each 12x46 CSS px bigger than its pane. The photos use a 600x466 pane: the open list, their tallest state, fits whole.
# The demo uses a 600x292 pane: Card, its tallest state, fits with one whole paragraph of conversation above it,
# and in every state the pane's top edge falls between two lines of conversation, never through one.
PHOTO_SIZE, DEMO_SIZE, SCALE = (612, 512), (612, 338), 2
STRIP, FONT_SIZE = 96, 32
# The GIF shows the pane at 1.5 times its CSS size, so it fits GitHub's README column with the list text near 19 px.
GIF_ZOOM, GIF_FPS = 1.5, 15


class Tern:
	def __init__(self, out: Path):
		self.proc = subprocess.Popen(
			["tern", "serve", "--control", "0", "--out", str(out)],
			stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
		)
		assert self.proc.stdout
		lines = iter(self.proc.stdout)
		for line in lines:
			if line.startswith("{") and '"control"' in line:
				self.port = str(json.loads(line)["control"]["port"])
				# serve keeps logging to this pipe, and blocks once nobody reads it.
				threading.Thread(target=lambda: all(True for _ in lines), daemon=True).start()
				return
		sys.exit("tern serve exited before it was ready")

	def __call__(self, *args: str) -> dict:
		run = subprocess.run(["tern", "ctl", "--control", self.port, *args], capture_output=True, text=True, encoding="utf-8")
		reply = json.loads(run.stdout or run.stderr)
		if not reply.get("ok"):
			sys.exit(f"tern ctl {' '.join(args)}: {reply}")
		return reply

	def rect(self, sel: str) -> list[float] | None:
		nodes = [n["rect"] for n in self("tree", sel)["nodes"] if n["rect"][3] > 0]
		return nodes[0] if nodes else None

	def quit(self):
		self("quit")
		self.proc.wait(timeout=30)


def ffmpeg(*args: str, cwd: Path | None = None):
	subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True, cwd=cwd)


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--mp4", type=Path, default=Path(tempfile.gettempdir()) / "tern-omp-todo-demo.mp4")
	ap.add_argument("--font", type=Path, default=Path(FONTS.get(sys.platform, FONTS["linux"])))
	opts = ap.parse_args()
	ASSETS.mkdir(parents=True, exist_ok=True)
	work = Path(tempfile.mkdtemp(prefix="tern-omp-todo-demo-"))
	step_file = work / "step"
	step_file.write_text("0")
	shutil.copy(opts.font, work / "font.ttf")
	t = Tern(work)
	try:
		t("size", *map(str, PHOTO_SIZE), str(SCALE))
		t("appearance", "dark")
		t("css", "demo", str(ROOT / "scripts" / "demo.css"))
		t("css", "base", str(ROOT / "css" / "base.css"))
		t("css", "layout", str(ROOT / "css" / "list.css"))
		t("tab", "new")
		t("wait", "1500")
		# shortcut: the command line is typed into the pane's shell unquoted, so paths with spaces break it.
		t("run", f'"{Path(sys.executable).as_posix()} {(ROOT / "scripts" / "demo_fixture.py").as_posix()} {step_file.as_posix()}"')
		t("wait", "800")
		assert t.rect(".tv"), "the new tab has no terminal pane"

		def pane() -> tuple[int, ...]:
			return tuple(round(v * SCALE) for v in t.rect(".tv"))

		def step(n: int):
			step_file.write_text(str(n))
			t("wait", "300")

		def layout(name: str):
			t("css", "layout", str(ROOT / "css" / f"{name}.css"))

		def minimize():
			t("css", "layout")
			t("css", "base")

		def restore():
			t("css", "base", str(ROOT / "css" / "base.css"))
			layout("list")

		def pill():
			t("click", '".sf-ck-pill"')

		def shot(name: str):
			x, y, w, h = pane()
			top = min(r[1] for r in map(t.rect, [
				"[data-role='omp.hud.todo'] > .sf-ck-pop",
				"[data-role='omp.hud.todo'] > .sf-ck-pill",
				"[data-role='omp.hud.status']",
			]) if r)
			png = Path(t("shot", name)["png"])
			cut = round((top - 16) * SCALE)
			ffmpeg("-i", str(png), "-vf", f"crop={w}:{y + h - cut}:{x}:{cut}", str(ASSETS / f"{name}.png"))

		shot("list")
		step(2)
		pill()
		shot("open")
		pill()
		layout("trail")
		shot("trail")
		layout("card")
		shot("card")
		step(0)
		layout("list")
		t("size", *map(str, DEMO_SIZE), str(SCALE))
		t("wait", "300")
		x, y, w, h = pane()

		# Each scene is one caption over one recording, held after its change a second for every three words.
		scenes = [
			("omp's todo list, docked above the status line", lambda: None),
			("It follows the agent as tasks finish", lambda: (step(1), t("wait", "1700"), step(2))),
			("Trail, a bar with one segment per task", lambda: layout("trail")),
			("Card, the phase with the current and next task", lambda: layout("card")),
			("Ctrl+Shift+U minimizes it to omp's own pill", minimize),
			("Ctrl+Shift+U again brings the list back", restore),
		]
		clips = []
		for i, (caption, act) in enumerate(scenes):
			words = len(caption.split())
			t("record", "start", f"scene{i}", "fps", "30")
			act()
			t("wait", str(round(1000 * (words / 3 + 0.8))))
			stop = t("record", "stop")
			if stop["seconds"] < words / 3 + 0.5:
				sys.exit(f"scene {i} lasts {stop['seconds']:.1f}s, too short to read {words} words")
			clips.append(Path(stop["video"]))
			(work / f"cap{i}.txt").write_text(caption, encoding="utf-8")
	finally:
		t.quit()

	crop = f"crop={w}:{h}:{x}:{y}"
	text = f"fontfile=font.ttf:fontsize={FONT_SIZE}:fontcolor=0xe6e8eb:x=(w-text_w)/2:y=h-{STRIP}+({STRIP}-line_h)/2"
	graph = ";".join(
		f"[{i}:v]{crop},pad=iw:ih+{STRIP}:0:0:color=0x0d0f14,drawtext=textfile=cap{i}.txt:{text},setsar=1[v{i}]"
		for i in range(len(clips))
	) + ";" + "".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0[out]"
	inputs = [a for c in clips for a in ("-i", str(c))]
	ffmpeg(*inputs, "-filter_complex", graph, "-map", "[out]", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
		"-pix_fmt", "yuv420p", "-movflags", "+faststart", str(opts.mp4.resolve()), cwd=work)
	gif = ASSETS / "demo.gif"
	# Flat UI needs no dither: each frame keeps only the rectangle that changed, in a palette built from those changes.
	palette = f"fps={GIF_FPS},scale={round(w / SCALE * GIF_ZOOM)}:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle"
	ffmpeg("-i", str(opts.mp4.resolve()), "-vf", palette, str(gif))
	for f in [opts.mp4, gif]:
		print(f"{f}  {f.stat().st_size / 1e6:.2f} MB")
	shutil.rmtree(work)


main()
