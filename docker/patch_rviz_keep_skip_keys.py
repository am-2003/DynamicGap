#!/usr/bin/env python3
"""Add 'k' (keep this stage) and 'n' (skip to the next) to arena-rosnav's ContinuousGapSelectionTool,
beside the 'p' key of patch_rviz_p_key.py, which must be applied first. While the tool is active they
call <prefix>il_keep/keep and <prefix>il_keep/skip (std_srvs/Trigger, il_tools/il_keep). The answer
stays in RViz's status bar for 3 s even while the mouse moves.

RViz passes a key to the tool only if it is no loaded tool's shortcut; with the tools in
rviz/arena.rviz both k and n get through (tested on noetic).

Run inside the container, then: cd /root/arena_ws && catkin build rviz_plugins
Refuses to patch twice.
"""
import sys

D = "/root/arena_ws/src/arena/arena-rosnav/utils/plugins/rviz_plugins/src/"
if len(sys.argv) > 1:
    D = sys.argv[1].rstrip("/") + "/"
H, C = D + "continuous_gap_selection_tool.h", D + "continuous_gap_selection_tool.cpp"
h, c = open(H).read(), open(C).read()
if "il_keep/keep" in c:
    sys.exit("already patched")
if "snapshotWorker" not in h:
    sys.exit("apply patch_rviz_p_key.py first")


def sub(text, old, new, n=1):
    if text.count(old) != n:
        sys.exit("anchor found %d times, not %d, nothing changed: %s" % (text.count(old), n, old))
    return text.replace(old, new)


h = sub(h, "  // 'p': save a snapshot (il_snapshot service) without leaving the tool\n",
        "  // without leaving the tool: 'p' saves a snapshot (il_snapshot service), 'k' keeps the\n"
        "  // benchmark stage on screen, 'n' skips to the next one (il_keep services)\n")
h = sub(h, "  bool snapBusy_ = false;\n",
        "  bool snapBusy_ = false;\n"
        "  ros::WallTime statusHoldUntil_;  // the mouse hints leave a key's answer up until then\n")

c = sub(c, "  if (event->key() == Qt::Key_P && !(event->modifiers() & (Qt::ControlModifier | Qt::AltModifier)))\n  {\n",
        """  const char* key_service = nullptr;
  if (!(event->modifiers() & (Qt::ControlModifier | Qt::AltModifier)))
  {
    if (event->key() == Qt::Key_P)
      key_service = "il_snapshot/save";
    else if (event->key() == Qt::Key_K)
      key_service = "il_keep/keep";
    else if (event->key() == Qt::Key_N)
      key_service = "il_keep/skip";
  }
  if (key_service)
  {
    if (event->isAutoRepeat())  // a held key counts once
      return 0;
""")
c = sub(c, "      if (snapBusy_)\n        return 0;\n",
        """      if (snapBusy_)
      {
        setStatus("Key ignored: still working on the last one, press again");
        statusHoldUntil_ = ros::WallTime::now() + ros::WallDuration(3.0);
        return 0;
      }
""")
c = sub(c, '+ "il_snapshot/save";', "+ key_service;")
c = sub(c, '    setStatus("Saving snapshot ...");\n', '    setStatus(QString("%1 ...").arg(key_service));\n')
c = sub(c, 'msg = "Snapshot: no service " + service + " (is il_snapshot running?)";',
        'msg = "No service " + service + " (is its node running?)";')
c = sub(c, 'msg = (srv.response.success ? "Snapshot saved: " : "Snapshot NOT saved: ") + srv.response.message;',
        'msg = (service.find("il_snapshot/") == std::string::npos ? "" :\n'
        '             srv.response.success ? "Snapshot saved: " : "Snapshot NOT saved: ") + srv.response.message;')
c = sub(c, 'msg = "Snapshot: service call failed";', 'msg = "Service call failed: " + service;')
c = sub(c, "      setStatus(QString::fromStdString(snapStatus_));\n",
        "      setStatus(QString::fromStdString(snapStatus_));\n"
        "      statusHoldUntil_ = ros::WallTime::now() + ros::WallDuration(3.0);\n")
c = sub(c, "    setStatus(s.str().c_str());\n",
        "    if (ros::WallTime::now() > statusHoldUntil_)\n      setStatus(s.str().c_str());\n")
c = sub(c, '  else\n  {\n    setStatus("Point at the ground to select a gap.");\n',
        '  else if (ros::WallTime::now() > statusHoldUntil_)\n  {\n    setStatus("Point at the ground to select a gap.");\n')
open(H, "w").write(h)
open(C, "w").write(c)
print("patched", H, C)
