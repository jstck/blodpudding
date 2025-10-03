#!/usr/bin/env python3
"""
Three semicircle packing problem solver.

Semicircle A: center at (0, 0), straight side up, radius 1
Semicircle B: center at (bx, 0), straight side down, radius 1
Semicircle C: one corner at (-1, 0), straight side tangent to B's curved part
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import sys
import argparse
import random


def calculate_c_geometry(bx):
    """
    Calculate the center and angle of semicircle C given B's x offset.

    C has one corner at (-1, 0) and its straight edge is tangent to B's circular arc.
    The curved part of C should be on the opposite side from A and B (no overlaps).

    Args:
        bx: X offset of semicircle B

    Returns:
        tuple: (cx, cy, theta_straight, theta_draw) - center coordinates,
               angle of straight edge, and angle for drawing
    """
    # C's straight edge (diameter) passes through (-1, 0) at angle theta
    # For this line to be tangent to B's circle (center at (bx, 0), radius 1):
    # Distance from (bx, 0) to the line must equal 1

    # We want C below the x-axis (negative y), angling downward to avoid A and B

    if bx + 1 < 1:
        raise ValueError(f"Invalid bx={bx}: bx + 1 must be >= 1")

    sin_theta = 1.0 / (bx + 1)
    theta = np.arcsin(sin_theta)

    # Mirror theta to go below the x-axis
    theta = -theta

    # If the straight edge goes from (-1, 0) at angle theta (negative),
    # the other corner is at (-1 + 2*cos(theta), 2*sin(theta))
    # The center is at the midpoint: (-1 + cos(theta), sin(theta))

    cx = -1 + np.cos(theta)
    cy = np.sin(theta)  # This will be negative

    # For drawing: we want the curved part to face away from the x-axis (downward)
    # The straight edge is at angle theta (negative)
    # Adding pi will flip the semicircle to the other side of the straight edge
    theta_draw = theta + np.pi

    return cx, cy, theta, theta_draw


def draw_semicircle(ax, cx, cy, radius, angle, color, label):
    """
    Draw a semicircle.

    Args:
        ax: matplotlib axis
        cx, cy: center coordinates
        radius: radius of semicircle
        angle: angle of the straight edge (in radians)
        color: color for the semicircle
        label: label text
    """
    # Create semicircle patch
    # Semicircle from angle to angle+pi
    wedge = patches.Wedge(
        (cx, cy), radius,
        np.degrees(angle), np.degrees(angle + np.pi),
        facecolor=color, edgecolor='black', linewidth=2, alpha=0.6
    )
    ax.add_patch(wedge)

    # Add straight edge
    x1 = cx + radius * np.cos(angle)
    y1 = cy + radius * np.sin(angle)
    x2 = cx + radius * np.cos(angle + np.pi)
    y2 = cy + radius * np.sin(angle + np.pi)
    ax.plot([x1, x2], [y1, y2], 'k-', linewidth=2)

    # Add label at center
    ax.text(cx, cy, label, fontsize=14, fontweight='bold',
            ha='center', va='center', color='black')

    # Add corner markers
    ax.plot(x1, y1, 'ko', markersize=4)
    ax.plot(x2, y2, 'ko', markersize=4)


def plot_semicircles(bx, plot_points=False, interval_deg=10, enclosing_circle=None):
    """
    Plot the three semicircle configuration for given bx.

    Args:
        bx: X offset of semicircle B
        plot_points: If True, plot sample points along the arcs
        interval_deg: Interval in degrees between plotted points
        enclosing_circle: (cx, cy, r) tuple for enclosing circle, or None
    """
    fig, ax = plt.subplots(figsize=(10, 10))

    # A: center at (0, 0), angle 0 (straight side along x-axis from (-1,0) to (1,0), curve up)
    ax_center = (0, 0)
    a_angle = 0

    # B: center at (bx, 0), angle pi (straight side along x-axis, curve down)
    bx_center = (bx, 0)
    b_angle = np.pi

    # C: calculated position
    cx, cy, c_angle_straight, c_angle_draw = calculate_c_geometry(bx)

    # Draw enclosing circle first (if provided)
    if enclosing_circle:
        enc_cx, enc_cy, enc_r = enclosing_circle
        circle = plt.Circle((enc_cx, enc_cy), enc_r, fill=False,
                           edgecolor='blue', linewidth=2, linestyle='--',
                           label=f'Enclosing circle (R={enc_r:.4f})', zorder=1)
        ax.add_patch(circle)
        ax.plot(enc_cx, enc_cy, 'b+', markersize=10, markeredgewidth=2, label='Enclosing center')

    # Draw semicircles
    draw_semicircle(ax, ax_center[0], ax_center[1], 1, a_angle, 'lightcoral', 'A')
    draw_semicircle(ax, bx_center[0], bx_center[1], 1, b_angle, 'lightgreen', 'B')
    draw_semicircle(ax, cx, cy, 1, c_angle_draw, 'lightblue', 'C')

    # Plot sample points if requested
    if plot_points:
        a_points = get_points_on_semicircle(0, 0, 1, a_angle, interval_deg)
        b_points = get_points_on_semicircle(bx, 0, 1, b_angle, interval_deg)
        c_points = get_points_on_semicircle(cx, cy, 1, c_angle_draw, interval_deg)

        for x, y, _ in a_points:
            ax.plot(x, y, 'ro', markersize=5, alpha=0.7)
        for x, y, _ in b_points:
            ax.plot(x, y, 'go', markersize=5, alpha=0.7)
        for x, y, _ in c_points:
            ax.plot(x, y, 'bo', markersize=5, alpha=0.7)

    # Mark special point at (-1, 0)
    ax.plot(-1, 0, 'ko', markersize=8, label='A corner / C corner', zorder=5)

    # Set equal aspect ratio and grid
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)
    ax.axhline(y=0, color='k', linewidth=0.5)
    ax.axvline(x=0, color='k', linewidth=0.5)

    # Calculate bounds
    margin = 0.5
    all_x = [ax_center[0] - 1, ax_center[0] + 1,
             bx_center[0] - 1, bx_center[0] + 1,
             cx - 1, cx + 1]
    all_y = [ax_center[1] - 1, ax_center[1] + 1,
             bx_center[1] - 1, bx_center[1] + 1,
             cy - 1, cy + 1]

    ax.set_xlim(min(all_x) - margin, max(all_x) + margin)
    ax.set_ylim(min(all_y) - margin, max(all_y) + margin)

    # Add title with parameters
    ax.set_title(f'Three Semicircle Packing\n' +
                 f'B X offset: {bx:.3f}, C angle: {np.degrees(c_angle_straight):.1f}°\n' +
                 f'C center: ({cx:.3f}, {cy:.3f})',
                 fontsize=12)

    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.legend()

    plt.tight_layout()
    return fig


def get_points_on_semicircle(cx, cy, radius, angle, interval_deg=10):
    """
    Get points along a semicircle arc, including corners and at regular intervals.

    Args:
        cx, cy: center coordinates
        radius: radius of semicircle
        angle: starting angle of the semicircle
        interval_deg: interval in degrees between points

    Returns:
        list of tuples: [(x, y, description), ...]
    """
    points = []

    # Generate angles from 0 to 180 degrees (pi radians) at specified intervals
    for deg in range(0, 181, interval_deg):
        a = np.radians(deg)
        x = cx + radius * np.cos(angle + a)
        y = cy + radius * np.sin(angle + a)

        if deg == 0:
            desc = "corner 1"
        elif deg == 180:
            desc = "corner 2"
        else:
            desc = f"{deg}°"

        points.append((x, y, desc))

    # Ensure we always include 180 degrees if not already there
    if 180 % interval_deg != 0:
        a = np.radians(180)
        x = cx + radius * np.cos(angle + a)
        y = cy + radius * np.sin(angle + a)
        points.append((x, y, "corner 2"))

    return points


def distance(p1, p2):
    """Calculate Euclidean distance between two points."""
    return np.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)


def circle_from_2_points(p1, p2):
    """Create smallest circle passing through 2 points."""
    cx = (p1[0] + p2[0]) / 2
    cy = (p1[1] + p2[1]) / 2
    r = distance(p1, p2) / 2
    return (cx, cy, r)


def circle_from_3_points(p1, p2, p3):
    """Create circle passing through 3 points using circumcircle formula."""
    ax, ay = p1
    bx, by = p2
    cx, cy = p3

    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))

    if abs(d) < 1e-10:
        # Points are collinear, return circle from 2 points
        return circle_from_2_points(p1, p2)

    ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
    uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d

    r = distance((ux, uy), p1)
    return (ux, uy, r)


def is_inside_circle(point, circle):
    """Check if point is inside or on the circle boundary."""
    cx, cy, r = circle
    return distance(point, (cx, cy)) <= r * (1 + 1e-6)  # Small tolerance


def welzl_helper(points, boundary, n):
    """
    Recursive helper for Welzl's algorithm.

    Args:
        points: list of points (shuffled)
        boundary: list of boundary points (max 3)
        n: number of points to consider

    Returns:
        (cx, cy, r) tuple representing the minimum enclosing circle
    """
    # Base cases
    if n == 0 or len(boundary) == 3:
        if len(boundary) == 0:
            return (0, 0, 0)
        elif len(boundary) == 1:
            return (boundary[0][0], boundary[0][1], 0)
        elif len(boundary) == 2:
            return circle_from_2_points(boundary[0], boundary[1])
        else:  # len(boundary) == 3
            return circle_from_3_points(boundary[0], boundary[1], boundary[2])

    # Recursive case
    p = points[n - 1]
    circle = welzl_helper(points, boundary, n - 1)

    # If p is inside the circle, return the circle
    if is_inside_circle(p, circle):
        return circle

    # Otherwise, p must be on the boundary
    return welzl_helper(points, boundary + [p], n - 1)


def minimum_enclosing_circle(points):
    """
    Find the minimum enclosing circle using Welzl's algorithm.

    Args:
        points: list of (x, y) tuples

    Returns:
        (cx, cy, r) tuple representing the center and radius
    """
    # Shuffle points for better average performance
    points_copy = list(points)
    random.shuffle(points_copy)

    return welzl_helper(points_copy, [], len(points_copy))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Three semicircle packing problem solver',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('bx', type=float, nargs='?', default=None,
                        help='X offset of semicircle B (default: 1.5, or use --bx-range)')
    parser.add_argument('--interval', type=int, default=10, metavar='DEG',
                        help='Interval in degrees between sample points (default: 10)')
    parser.add_argument('--plot-points', action='store_true',
                        help='Plot sample points on the visualization')
    parser.add_argument('--plot', action='store_true',
                        help='Show graphical plot window')
    parser.add_argument('--print-points', action='store_true',
                        help='Print coordinates of all sample points')
    parser.add_argument('--bx-range', nargs=2, type=float, metavar=('MIN', 'MAX'),
                        help='Range of B X offsets to test for efficiency plot')
    parser.add_argument('--bx-samples', type=int, default=20, metavar='N',
                        help='Number of sample points in bx range (default: 20)')

    args = parser.parse_args()

    # Determine if we're doing a range analysis or single point
    if args.bx_range:
        # Range mode
        bx_min, bx_max = args.bx_range

        if bx_min >= bx_max:
            print("Error: bx-range MIN must be less than MAX")
            sys.exit(1)

        print(f"B X offset range: [{bx_min}, {bx_max}]")
        print(f"Number of samples: {args.bx_samples}")
        print(f"Point interval: {args.interval}°")
        print()

        # Sample bx values
        bx_values = np.linspace(bx_min, bx_max, args.bx_samples)
        efficiencies = []
        radii = []

        print("Computing packing efficiencies...")
        for bx in bx_values:
            try:
                cx, cy, theta_straight, theta_draw = calculate_c_geometry(bx)

                # Get points for each semicircle
                a_points = get_points_on_semicircle(0, 0, 1, 0, args.interval)
                b_points = get_points_on_semicircle(bx, 0, 1, np.pi, args.interval)
                c_points = get_points_on_semicircle(cx, cy, 1, theta_draw, args.interval)

                # Collect all points
                all_points = [(x, y) for x, y, _ in a_points]
                all_points.extend([(x, y) for x, y, _ in b_points])
                all_points.extend([(x, y) for x, y, _ in c_points])

                # Calculate enclosing circle
                enc_cx, enc_cy, enc_r = minimum_enclosing_circle(all_points)

                # Calculate efficiency
                semicircle_area = np.pi / 2
                total_area = 3 * semicircle_area
                enclosing_area = np.pi * enc_r ** 2
                efficiency = (total_area / enclosing_area) * 100

                efficiencies.append(efficiency)
                radii.append(enc_r)

            except ValueError:
                efficiencies.append(np.nan)
                radii.append(np.nan)

        # Find optimal bx
        valid_indices = [i for i, e in enumerate(efficiencies) if not np.isnan(e)]
        if valid_indices:
            max_idx = max(valid_indices, key=lambda i: efficiencies[i])
            optimal_bx = bx_values[max_idx]
            optimal_efficiency = efficiencies[max_idx]
            optimal_radius = radii[max_idx]

            print()
            print("=" * 60)
            print("OPTIMAL PACKING")
            print("=" * 60)
            print(f"B X offset: {optimal_bx:.6f}")
            print(f"Enclosing radius: {optimal_radius:.6f}")
            print(f"Packing efficiency: {optimal_efficiency:.2f}%")
            print()

        # Plot efficiency vs bx
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

        ax1.plot(bx_values, efficiencies, 'b-', linewidth=2)
        ax1.set_xlabel('B X Offset')
        ax1.set_ylabel('Packing Efficiency (%)')
        ax1.set_title('Packing Efficiency vs B X Offset')
        ax1.grid(True, alpha=0.3)
        if valid_indices:
            ax1.axvline(optimal_bx, color='r', linestyle='--', label=f'Optimal: {optimal_bx:.4f}')
            ax1.legend()

        ax2.plot(bx_values, radii, 'g-', linewidth=2)
        ax2.set_xlabel('B X Offset')
        ax2.set_ylabel('Enclosing Circle Radius')
        ax2.set_title('Enclosing Circle Radius vs B X Offset')
        ax2.grid(True, alpha=0.3)
        if valid_indices:
            ax2.axvline(optimal_bx, color='r', linestyle='--', label=f'Optimal: {optimal_bx:.4f}')
            ax2.legend()

        plt.tight_layout()
        plt.show()

        sys.exit(0)

    # Single point mode
    if args.bx is None:
        args.bx = 1.5

    print(f"B X offset: {args.bx}")
    print(f"Point interval: {args.interval}°")
    print()

    try:
        cx, cy, theta_straight, theta_draw = calculate_c_geometry(args.bx)
        print(f"C center: ({cx:.6f}, {cy:.6f})")
        print(f"C straight edge angle: {np.degrees(theta_straight):.3f}°")
        print(f"C draw angle: {np.degrees(theta_draw):.3f}°")
        print()

        # Get points for each semicircle
        a_points = get_points_on_semicircle(0, 0, 1, 0, args.interval)
        b_points = get_points_on_semicircle(args.bx, 0, 1, np.pi, args.interval)
        c_points = get_points_on_semicircle(cx, cy, 1, theta_draw, args.interval)

        # Print points if requested
        if args.print_points:
            print("=" * 60)
            print("SEMICIRCLE A (center: (0, 0), angle: 0°)")
            print("=" * 60)
            for x, y, desc in a_points:
                print(f"  {desc:10s}: ({x:8.5f}, {y:8.5f})")
            print()

            print("=" * 60)
            print(f"SEMICIRCLE B (center: ({args.bx}, 0), angle: 180°)")
            print("=" * 60)
            for x, y, desc in b_points:
                print(f"  {desc:10s}: ({x:8.5f}, {y:8.5f})")
            print()

            print("=" * 60)
            print(f"SEMICIRCLE C (center: ({cx:.5f}, {cy:.5f}), angle: {np.degrees(theta_draw):.1f}°)")
            print("=" * 60)
            for x, y, desc in c_points:
                print(f"  {desc:10s}: ({x:8.5f}, {y:8.5f})")
            print()

        # Calculate minimum enclosing circle using Welzl's algorithm
        print("=" * 60)
        print("MINIMUM ENCLOSING CIRCLE (Welzl's Algorithm)")
        print("=" * 60)

        # Collect all points (just coordinates, not descriptions)
        all_points = [(x, y) for x, y, _ in a_points]
        all_points.extend([(x, y) for x, y, _ in b_points])
        all_points.extend([(x, y) for x, y, _ in c_points])

        print(f"Total points: {len(all_points)}")

        enc_cx, enc_cy, enc_r = minimum_enclosing_circle(all_points)
        print(f"Center: ({enc_cx:.6f}, {enc_cy:.6f})")
        print(f"Radius: {enc_r:.6f}")

        # Calculate packing efficiency
        semicircle_area = np.pi / 2  # Area of one semicircle of radius 1
        total_area = 3 * semicircle_area
        enclosing_area = np.pi * enc_r ** 2
        efficiency = (total_area / enclosing_area) * 100
        print(f"Packing efficiency: {efficiency:.2f}%")
        print()

        # Show plot if requested
        if args.plot:
            fig = plot_semicircles(args.bx, args.plot_points, args.interval, (enc_cx, enc_cy, enc_r))
            plt.show()

    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
