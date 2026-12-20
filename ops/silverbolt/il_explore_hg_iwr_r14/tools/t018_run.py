#!/usr/bin/env python3
"""T018 (silverbolt): hg_iwr_r14 on il_kept_v2, il_dgap_fail_v2, il_snapshots_v2, one suite at a time.

Same launch as il_eval_model's run_model (learned_gap_scorer + model path, benchmark suite, record_il), but
started directly: no wall-clock limit. ped_vmax:=0.25 is passed as in T016. Video: Xvfb :95 and a second RViz
with software GL, recorded by ffmpeg x11grab (as T014). The launch's own RViz gets no DISPLAY.
A suite ends when the benchmark log says COMPLETED, or the launch ends. If move_base_flex is gone for 60 s
(a crash), the suite is stopped and noted, and the driver goes on with the next suite (no restart).
usage: t018_run.py [suite ...]   (default: the three suites in task order)
"""
import os
import subprocess
import sys
import time

import rospkg

sys.path.insert(0, "/root/arena_ws/src/planners/dynamic_gap/il_tools")
from il_launch import LAUNCH_PATTERN, PLANNER_PATTERN, benchmark_runs, launch_env, running, stop_launch  # noqa: E402

MODEL = "/root/il_data/models/aditya_ewan_hg_iwr_r14_seed0/gap_scorer.json"
BASE = "/root/il_data/hg_iwr_r14_explore"
SUITES = sys.argv[1:] or ["il_kept_v2", "il_dgap_fail_v2", "il_snapshots_v2"]
DISP = ":95"          # recorded display (second RViz)
LAUNCH_DISP = ":94"   # the launch's own display (pedsim_simulator needs Qt; the launch RViz goes there)
os.makedirs(BASE, exist_ok=True)
LOG = open(os.path.join(BASE, "driver.log"), "a")


def log(msg):
    print(time.strftime("%F %T"), msg, file=LOG, flush=True)


def anything_running():
    out = subprocess.run(["pgrep", "-af", "bin/[r]oslaunch|[r]osmaster|[g]zserver|[d]elay_restart|[i]l_eval"],
                         stdout=subprocess.PIPE, text=True).stdout.strip()
    return out


def sh_ok(cmd):
    return subprocess.run(["bash", "-c", cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def start_recording(vdir, started):
    """Wait for the benchmark to be up, then a software-GL RViz on :95 and ffmpeg. Returns (rviz, ffmpeg)."""
    end = time.time() + 600
    alive = lambda: time.time() - started < 30 or running(LAUNCH_PATTERN) or running("delay_restart.py")
    while time.time() < end and alive() and not sh_ok("timeout 3 rosparam get /benchmark_resume 2>/dev/null | grep -q true"):
        time.sleep(0.5)
    while time.time() < end and alive() and not sh_ok("timeout 3 rosnode list 2>/dev/null | grep -q task_generator_node"):
        time.sleep(0.5)
    env = dict(os.environ, DISPLAY=DISP, IL_SOFTWARE_GL="1", __GLX_VENDOR_LIBRARY_NAME="mesa",
               LIBGL_ALWAYS_SOFTWARE="1", QT_QPA_PLATFORM="xcb")
    rviz_cfg = subprocess.check_output(["rospack", "find", "dynamic_gap"], text=True).strip() + "/rviz/arena.rviz"
    rviz = subprocess.Popen(["/opt/ros/noetic/lib/rviz/rviz", "-d", rviz_cfg, "__name:=rviz_recording"],
                            stdout=open(os.path.join(vdir, "rviz_recording.log"), "w"), stderr=subprocess.STDOUT,
                            env=env, start_new_session=True)
    open(os.path.join(vdir, "video_start_wall.txt"), "w").write("%.6f\n" % time.time())
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0",
                           "-video_size", "1400x1050", "-framerate", "20", "-i", DISP, "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", os.path.join(vdir, "screen.mkv")],
                          stdin=subprocess.PIPE, stdout=open(os.path.join(vdir, "ffmpeg.log"), "w"),
                          stderr=subprocess.STDOUT, start_new_session=True)
    return rviz, ff


def stop_recording(rviz, ff, vdir):
    try:
        ff.communicate(b"q", timeout=30)
    except subprocess.TimeoutExpired:
        ff.send_signal(2)
        ff.wait(30)
    rviz.terminate()
    try:
        rviz.wait(15)
    except subprocess.TimeoutExpired:
        rviz.kill()
    open(os.path.join(vdir, "video_done"), "w").write("done\n")


def run_suite(suite):
    out = os.path.join(BASE, suite)
    vdir = os.path.join(out, "video")
    os.makedirs(vdir, exist_ok=True)
    busy = anything_running()
    if busy:
        log("%s NOT started, something is running:\n%s" % (suite, busy))
        return "not started"
    started = time.time()
    open(os.path.join(out, "launch_start_wall.txt"), "w").write("%.6f\n" % started)
    cmd = ["roslaunch", "arena_bringup", "start_trials.launch",
           "learned_gap_scorer:=true", "learned_gap_scorer_path:=" + MODEL,
           "tm_modules:=benchmark", "benchmark_suite:=" + suite + ".yaml", "record_il:=true",
           "il_data_root:=" + os.path.join(out, "sessions"), "il_operator:=model_hg_iwr_r14", "ped_vmax:=0.25"]
    log("%s launch: %s" % (suite, " ".join(cmd)))
    # pedsim_simulator needs a Qt display: the launch gets its own Xvfb (LAUNCH_DISP), as in il_eval_model
    env = launch_env(DISPLAY=LAUNCH_DISP, LIBGL_ALWAYS_SOFTWARE="1", QT_QPA_PLATFORM="xcb",
                     DISABLE_ROS1_EOL_WARNINGS="1")
    subprocess.Popen(cmd, stdout=open(os.path.join(out, "launch.log"), "w"), stderr=subprocess.STDOUT,
                     start_new_session=True, env=env)
    rviz, ff = start_recording(vdir, started)
    log("%s recording started" % suite)
    bdir = os.path.join(rospkg.RosPack().get_path("arena_bringup"), "configs", "benchmark")
    status, missing_since, planner_lost = None, None, False
    time.sleep(20)
    while status is None:
        if any(ok for _, ok in benchmark_runs(bdir, suite + ".yaml", started)):
            status = "completed"
            break
        if not (running(LAUNCH_PATTERN) or running("rosmaster") or running("delay_restart.py")):
            status = "launch ended"
            break
        if running(PLANNER_PATTERN) or running("delay_restart.py"):
            missing_since = None
        else:
            missing_since = missing_since or time.time()
            if time.time() - missing_since > 60:
                planner_lost = True
                status = "planner lost (move_base_flex gone > 60 s), suite stopped"
                break
        time.sleep(5)
    log("%s status: %s after %.1f min" % (suite, status, (time.time() - started) / 60))
    time.sleep(5)  # the recorder closes its bag after the master stops
    stop_launch()
    stop_recording(rviz, ff, vdir)
    open(os.path.join(out, "status.txt"), "w").write("%s\nplanner_lost: %s\nwall_min: %.1f\n" % (
        status, planner_lost, (time.time() - started) / 60))
    log("%s stopped, leftovers: %s" % (suite, anything_running() or "none"))
    return status


def main():
    log("driver start pid %d, suites %s" % (os.getpid(), SUITES))
    xvfb = subprocess.Popen(["Xvfb", DISP, "-screen", "0", "1400x1050x24", "-nolisten", "tcp"],
                            stdout=open(os.path.join(BASE, "xvfb95.log"), "w"), stderr=subprocess.STDOUT,
                            start_new_session=True)
    xvfb2 = subprocess.Popen(["Xvfb", LAUNCH_DISP, "-screen", "0", "1280x1024x24", "-nolisten", "tcp"],
                             stdout=open(os.path.join(BASE, "xvfb94.log"), "w"), stderr=subprocess.STDOUT,
                             start_new_session=True)
    time.sleep(3)
    try:
        for s in SUITES:
            run_suite(s)
            time.sleep(15)
    finally:
        xvfb.terminate()
        xvfb2.terminate()
        log("driver end")


if __name__ == "__main__":
    main()
