#!/usr/bin/env python3
"""Add a 'p' key to arena-rosnav's ContinuousGapSelectionTool (rviz_plugins): while the tool is
active, 'p' calls <prefix>il_snapshot/save (std_srvs/Trigger, il_tools/il_snapshot) in a
background thread and shows the result in RViz's status bar. The tool stays active, so the cursor
is never interrupted. RViz passes keys that are not a tool shortcut to the active tool; 'p' is free
(s, i, m, f, n, g are taken).

Run inside the container, then: cd /root/arena_ws && catkin build rviz_plugins
Saves the originals as .orig beside the files; refuses to patch twice.
"""
import re
import sys

D = "/root/arena_ws/src/arena/arena-rosnav/utils/plugins/rviz_plugins/src/"
if len(sys.argv) > 1:
    D = sys.argv[1].rstrip("/") + "/"
H, C = D + "continuous_gap_selection_tool.h", D + "continuous_gap_selection_tool.cpp"
h, c = open(H).read(), open(C).read()
if "snapshotWorker" in h:
    sys.exit("already patched")


def sub(text, old, new, what):
    if old not in text:
        sys.exit("anchor not found (%s): nothing changed" % what)
    return text.replace(old, new, 1)


h2 = sub(h, "#include <geometry_msgs/PointStamped.h>",
         "#include <geometry_msgs/PointStamped.h>\n#include <mutex>\n#include <string>\nclass QKeyEvent;", "header include")
h2 = sub(h2, "  virtual void deactivate();",
         "  virtual void deactivate();\n"
         "  // 'p': save a snapshot (il_snapshot service) without leaving the tool\n"
         "  virtual int processKeyEvent(QKeyEvent* event, rviz::RenderPanel* panel);", "deactivate decl")
h2 = sub(h2, "  ros::Publisher trajpub_;",
         "  ros::Publisher trajpub_;\n"
         "  void snapshotWorker(std::string service);\n"
         "  std::mutex snapMutex_;\n"
         "  std::string snapStatus_;\n"
         "  bool snapBusy_ = false;", "trajpub_ member")

c2 = sub(c, "#include <sstream>",
         "#include <sstream>\n#include <thread>\n#include <QKeyEvent>\n#include <std_srvs/Trigger.h>", "cpp include")
m = re.search(r"void ContinuousGapSelectionTool::timerCallback\(const ros::WallTimerEvent&\)\s*\{", c2)
if not m:
    sys.exit("anchor not found (timerCallback): nothing changed")
c2 = c2[:m.end()] + """
  {
    std::lock_guard<std::mutex> lock(snapMutex_);
    if (!snapBusy_ && !snapStatus_.empty())
    {
      setStatus(QString::fromStdString(snapStatus_));
      snapStatus_.clear();
    }
  }""" + c2[m.end():]
c2 += """

namespace rviz {  // the tool lives in namespace rviz

int ContinuousGapSelectionTool::processKeyEvent(QKeyEvent* event, rviz::RenderPanel* panel)
{
  if (event->key() == Qt::Key_P && !(event->modifiers() & (Qt::ControlModifier | Qt::AltModifier)))
  {
    {
      std::lock_guard<std::mutex> lock(snapMutex_);
      if (snapBusy_)
        return 0;
      snapBusy_ = true;
    }
    std::string topic = cursor_pub_.getTopic();  // <prefix>gap_selection_cursor
    std::string service = topic.substr(0, topic.rfind('/') + 1) + "il_snapshot/save";
    setStatus("Saving snapshot ...");
    std::thread(&ContinuousGapSelectionTool::snapshotWorker, this, service).detach();
    return 0;
  }
  return rviz::Tool::processKeyEvent(event, panel);
}

void ContinuousGapSelectionTool::snapshotWorker(std::string service)
{
  std::string msg;
  if (!ros::service::waitForService(service, ros::Duration(0.5)))
    msg = "Snapshot: no service " + service + " (is il_snapshot running?)";
  else
  {
    std_srvs::Trigger srv;
    if (ros::service::call(service, srv))
      msg = (srv.response.success ? "Snapshot saved: " : "Snapshot NOT saved: ") + srv.response.message;
    else
      msg = "Snapshot: service call failed";
  }
  ROS_INFO_STREAM("[gap selection tool] " << msg);
  std::lock_guard<std::mutex> lock(snapMutex_);
  snapStatus_ = msg;
  snapBusy_ = false;
}

}  // namespace rviz
"""
open(H + ".orig", "w").write(h)
open(C + ".orig", "w").write(c)
open(H, "w").write(h2)
open(C, "w").write(c2)
print("patched", H, C)
