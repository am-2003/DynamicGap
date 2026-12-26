#pragma once
// Two-step gap lookahead, the planner's copy of il_model.gap_lookahead (il_tools/il_model.py):
// keep the two in step (constants and arithmetic). From a candidate's trajectory end T, with the
// scene moved forward to the time the robot gets there (constant ground velocity), sweep rays
// towards the goal and find the openings the robot could go through next. Returns
// [n_open, best_width, best_offset, best_free, best_clear, known] for the best opening
// (smallest angle off the goal direction). Header-only, std only, so it can be tested on its own.

#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <vector>

namespace dynamic_gap
{
namespace gap_lookahead
{
    struct Edge
    {
        double x, y;            // position, robot frame
        double gvx, gvy;        // velocity over the ground (0 if unknown)
        int obstacleNeighbor;   // index of the next edge across the obstacle, -1 if none
    };

    constexpr double V_NOM = 0.5, T_MIN = 0.5, T_MAX = 4.0;
    constexpr int RAYS = 37;
    constexpr double RAY_LEN = 3.0, FREE_OK = 2.0, PED_R = 0.35, MOVING = 0.1;
    constexpr int MIN_RAYS = 5;
    inline double step() { return 5.0 * M_PI / 180.0; }

    inline double raySegment(double ox, double oy, double dx, double dy, double ax, double ay, double bx, double by)
    {
        const double ex = bx - ax, ey = by - ay;
        const double den = dx * ey - dy * ex;
        if (std::abs(den) < 1e-12)
            return std::numeric_limits<double>::infinity();
        const double wx = ax - ox, wy = ay - oy;
        const double t = (wx * ey - wy * ex) / den;
        const double u = (wx * dy - wy * dx) / den;
        return (t >= 0.0 && u >= 0.0 && u <= 1.0) ? t : std::numeric_limits<double>::infinity();
    }

    inline double rayDisc(double ox, double oy, double dx, double dy, double cx, double cy, double r)
    {
        const double wx = cx - ox, wy = cy - oy;
        if (wx * wx + wy * wy <= r * r)
            return 0.0;
        const double b = wx * dx + wy * dy;
        const double disc = b * b - (wx * wx + wy * wy - r * r);
        if (b <= 0.0 || disc < 0.0)
            return std::numeric_limits<double>::infinity();
        return b - std::sqrt(disc);
    }

    inline std::array<double, 6> compute(bool known, double tx, double ty, double gx, double gy, const std::vector<Edge> & edges)
    {
        std::array<double, 6> out = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
        if (!known || !std::isfinite(tx) || !std::isfinite(ty) || !std::isfinite(gx) || !std::isfinite(gy))
            return out;
        const double t1 = std::min(std::max(std::hypot(tx, ty) / V_NOM, T_MIN), T_MAX);
        const int n = edges.size();
        std::vector<double> px(n), py(n);
        std::vector<std::array<double, 2>> discs;
        for (int i = 0; i < n; i++)
        {
            px[i] = edges[i].x + edges[i].gvx * t1;
            py[i] = edges[i].y + edges[i].gvy * t1;
            if (std::hypot(edges[i].gvx, edges[i].gvy) > MOVING)
                discs.push_back({px[i], py[i]});
        }
        std::vector<std::array<int, 2>> segs;
        for (int i = 0; i < n; i++)
            if (i % 2 == 1 && edges[i].obstacleNeighbor >= 0 && edges[i].obstacleNeighbor < n)
                segs.push_back({i, edges[i].obstacleNeighbor});
        const double phi0 = std::atan2(gy - ty, gx - tx);
        const double centre = (RAYS - 1) / 2.0;
        std::vector<double> freeD(RAYS);
        for (int m = 0; m < RAYS; m++)
        {
            const double a = phi0 + (m - centre) * step();
            const double dx = std::cos(a), dy = std::sin(a);
            double f = RAY_LEN;
            for (const auto & s : segs)
                f = std::min(f, raySegment(tx, ty, dx, dy, px[s[0]], py[s[0]], px[s[1]], py[s[1]]));
            for (const auto & c : discs)
                f = std::min(f, rayDisc(tx, ty, dx, dy, c[0], c[1], PED_R));
            freeD[m] = f;
        }
        std::vector<std::array<int, 2>> runs;
        int start = -1;
        for (int m = 0; m <= RAYS; m++)
        {
            const bool ok = m < RAYS && freeD[m] >= FREE_OK;
            if (ok && start < 0)
                start = m;
            else if (!ok && start >= 0)
            {
                if (m - start >= MIN_RAYS)
                    runs.push_back({start, m - 1});
                start = -1;
            }
        }
        out[5] = 1.0;
        if (runs.empty())
        {
            out[2] = M_PI;
            return out;
        }
        auto offset = [&](const std::array<int, 2> & r) { return std::abs((r[0] + r[1]) / 2.0 - centre) * step(); };
        int best = 0;   // the first of equals, as Python's min
        for (int k = 1; k < int(runs.size()); k++)
            if (offset(runs[k]) < offset(runs[best]))
                best = k;
        const auto & r = runs[best];
        double sum = 0.0;
        for (int m = r[0]; m <= r[1]; m++)
            sum += freeD[m];
        const double a = phi0 + ((r[0] + r[1]) / 2.0 - centre) * step();
        const double vx = FREE_OK * std::cos(a), vy = FREE_OK * std::sin(a);
        const double L = vx * vx + vy * vy;
        double clear = RAY_LEN;
        for (const auto & c : discs)
        {
            const double u = std::max(0.0, std::min(1.0, ((c[0] - tx) * vx + (c[1] - ty) * vy) / L));
            clear = std::min(clear, std::hypot(c[0] - tx - u * vx, c[1] - ty - u * vy));
        }
        out[0] = double(runs.size());
        out[1] = (r[1] - r[0]) * step();
        out[2] = offset(r);
        out[3] = sum / (r[1] - r[0] + 1);
        out[4] = clear;
        return out;
    }
}  // namespace gap_lookahead
}  // namespace dynamic_gap
