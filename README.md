# Three Semicircle Packing Problem Solver

A Python tool for analyzing the packing efficiency of three semicircles with geometric constraints, using Welzl's algorithm to find the minimum enclosing circle.

## Problem Description

This solver addresses a constrained packing problem with three semicircles of radius 1:

- **Semicircle A**: Center at (0, 0), straight edge horizontal facing up (along y=0), curved part extends into y>0
- **Semicircle B**: Center at (bx, 0), straight edge horizontal facing down (along y=0), curved part extends into y<0
- **Semicircle C**: One corner fixed at (-1, 0) (shared with A's left corner), positioned such that its straight edge is tangent to B's circular arc, with the curved part positioned to avoid overlap with A and B

The key variable is `bx` - the X offset of semicircle B. As `bx` changes, C's position and orientation automatically adjust to maintain the tangency constraint.

## How It Works

### Geometry Calculation

The position of semicircle C is calculated using the tangency constraint:

1. C's straight edge (diameter) passes through the fixed point (-1, 0) at some angle θ
2. For this line to be tangent to B's circle (centered at (bx, 0) with radius 1), the distance from B's center to the line must equal 1
3. Using the point-to-line distance formula: `sin(θ) * (bx + 1) = 1`
4. Solving: `θ = arcsin(1 / (bx + 1))`
5. To position C below the x-axis (avoiding overlap): `θ = -arcsin(1 / (bx + 1))`
6. C's center is then at: `(-1 + cos(θ), sin(θ))`
7. For drawing, the semicircle is rotated by π to place the curved part away from A and B

### Point Sampling

To compute the minimum enclosing circle, points are sampled along each semicircle's arc:

- Points are generated at regular angular intervals (default: 10°)
- For each semicircle, points span from 0° to 180° relative to the semicircle's orientation
- The corners (endpoints of the diameter) are always included

### Minimum Enclosing Circle (Welzl's Algorithm)

The solver uses Welzl's algorithm, an efficient randomized algorithm for finding the smallest circle enclosing a set of points:

1. **Base cases**:
   - 0 boundary points: Return minimal circle for remaining points
   - 1 boundary point: Point itself with radius 0
   - 2 boundary points: Circle with these points as diameter endpoints
   - 3 boundary points: Circumcircle of the three points

2. **Recursive case**:
   - Randomly shuffle input points (improves average performance)
   - For each point p:
     - Recursively compute circle for remaining points
     - If p is inside the circle, return it
     - Otherwise, p must be on the boundary - recurse with p added to boundary set

3. **Expected time complexity**: O(n) where n is the number of points

### Packing Efficiency

Packing efficiency is calculated as:

```
efficiency = (total_semicircle_area / enclosing_circle_area) * 100

where:
  total_semicircle_area = 3 * (π * r² / 2) = 3π/2  (three semicircles of radius 1)
  enclosing_circle_area = π * R²  (R = radius of minimum enclosing circle)
```

## Usage

### Single Configuration Analysis

Analyze a specific B X offset value:

```bash
# Basic usage - just show enclosing circle info
python semicircle_packing.py 0.44

# Show the visualization
python semicircle_packing.py 0.44 --plot

# Print all sample point coordinates
python semicircle_packing.py 0.44 --print-points

# Show sample points on the plot
python semicircle_packing.py 0.44 --plot --plot-points

# Use finer sampling (5° instead of 10°)
python semicircle_packing.py 0.44 --interval 5 --plot
```

### Range Analysis (Find Optimal Packing)

Test multiple B X offset values to find the optimal configuration:

```bash
# Test range from 0.1 to 2.0 with 20 samples (default)
python semicircle_packing.py --bx-range 0.1 2.0

# Use 50 samples for better resolution
python semicircle_packing.py --bx-range 0.1 2.0 --bx-samples 50

# Use finer point sampling for more accurate results
python semicircle_packing.py --bx-range 0.1 2.0 --bx-samples 50 --interval 5

# Narrow down to a specific region
python semicircle_packing.py --bx-range 0.3 0.5 --bx-samples 100 --interval 2
```

## Command Line Arguments

### Positional Arguments

- `bx` (optional): X offset of semicircle B. Default: 1.5. Not used if `--bx-range` is specified.

### Optional Arguments

- `--interval DEG`: Interval in degrees between sample points on each semicircle arc. Default: 10. Smaller values give more accurate enclosing circles but slower computation.

- `--plot`: Show graphical visualization window (matplotlib). Without this flag, only terminal output is shown.

- `--plot-points`: Plot sample points on the visualization (shown as colored dots). Requires `--plot`.

- `--print-points`: Print coordinates of all sampled points to the terminal.

- `--bx-range MIN MAX`: Instead of analyzing a single configuration, test a range of B X offset values. Generates efficiency plots and finds the optimal configuration.

- `--bx-samples N`: Number of sample points when using `--bx-range`. Default: 20. More samples give smoother plots and better optimal value detection.

## Output

### Single Configuration Mode

Terminal output includes:
- B X offset value
- C's center coordinates
- C's straight edge angle
- Total number of sample points
- Minimum enclosing circle center and radius
- Packing efficiency percentage

Optional visualization shows:
- Three semicircles (A in red, B in green, C in blue)
- Minimum enclosing circle (dashed blue line)
- Sample points (if `--plot-points` specified)
- Key geometric features marked

### Range Analysis Mode

Terminal output includes:
- Range parameters
- Optimal B X offset value
- Optimal enclosing radius
- Maximum packing efficiency

Visualization shows two plots:
1. Packing efficiency vs B X offset
2. Enclosing circle radius vs B X offset
Both plots mark the optimal value with a vertical red line.

## Examples

### Find the optimal packing

```bash
python semicircle_packing.py --bx-range 0.0 3.0 --bx-samples 100
```

This will test 100 different B X offset values and show you which gives the best packing efficiency.

### Visualize a specific configuration

```bash
python semicircle_packing.py 0.41 --plot --plot-points --interval 5
```

This shows the configuration with bx=0.41 (near optimal), with sample points visible every 5°.

### High-precision analysis

```bash
python semicircle_packing.py 0.414 --interval 1 --plot --print-points
```

Uses 1° sampling (181 points per semicircle) for maximum accuracy.

## Dependencies

- Python 3.7+
- numpy
- matplotlib
- argparse (standard library)

Install dependencies:
```bash
pip install numpy matplotlib
```

## Code Structure

### Main Functions

- `calculate_c_geometry(bx)`: Computes C's center and orientation given B's X offset
- `get_points_on_semicircle(cx, cy, radius, angle, interval_deg)`: Samples points along a semicircle arc
- `minimum_enclosing_circle(points)`: Welzl's algorithm implementation
- `welzl_helper(points, boundary, n)`: Recursive helper for Welzl's algorithm
- `circle_from_2_points(p1, p2)`: Computes smallest circle through 2 points
- `circle_from_3_points(p1, p2, p3)`: Computes circumcircle of 3 points
- `plot_semicircles(...)`: Generates matplotlib visualization
- `draw_semicircle(...)`: Draws a single semicircle on a matplotlib axis

### Algorithm Notes

1. **Randomization**: Welzl's algorithm shuffles points before processing, which is crucial for O(n) expected time. Different runs may produce slightly different enclosing circles due to numerical precision, but results should be very close.

2. **Numerical Tolerance**: The `is_inside_circle()` function uses a small tolerance factor (1 + 1e-6) to handle floating-point precision issues.

3. **Degenerate Cases**: The 3-point circle calculation handles collinear points by falling back to the 2-point solution.

## Limitations

- B X offset must satisfy `bx + 1 >= 1`, i.e., `bx >= 0`, for C's geometry to be valid
- Very small intervals (< 1°) dramatically increase computation time
- Welzl's algorithm is randomized; results may vary slightly due to numerical precision
- The enclosing circle is computed from sampled points, not analytically, so accuracy depends on sampling density

## Future Improvements

Potential enhancements:
- Analytical solution for minimum enclosing circle (would eliminate sampling dependency)
- Optimization algorithms (gradient descent, etc.) to find exact optimal bx
- Animation showing how C moves as bx changes
- 3D visualization option
- Export results to CSV/JSON
- Parallel computation for range analysis
