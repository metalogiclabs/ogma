"""Exercise generated C in the same C++ inclusion mode as the ROS node."""
import ctypes
from fractions import Fraction
import math
from pathlib import Path
import random
import subprocess
import sys
import tempfile

from acceptance import CASES

src = Path(sys.argv[1]).resolve()
spec, = src.glob('*.c')
name = spec.stem
unit = f"""
#include <cmath>
#include <cstdint>
#include "{name}_types.h"
#include "{name}.h"
#include "{name}.c"
double input_signal;
static int count;
void handlerKeepRoverInCheck() {{ ++count; }}
extern "C" int probe(double x) {{
    count = 0;
    input_signal = x;
    step();
    return count;
}}
"""
with tempfile.TemporaryDirectory() as tmp:
    lib = Path(tmp) / 'monitor.so'
    subprocess.run(['g++', '-std=c++17', '-O2', '-fPIC', '-shared',
                    '-Wl,-z,defs', '-I', str(src), '-x', 'c++', '-', '-o', str(lib)],
                   input=unit, text=True, check=True)
    probe = ctypes.CDLL(str(lib)).probe
    probe.argtypes = [ctypes.c_double]
    probe.restype = ctypes.c_int
    rng = random.Random(1004)
    xs = [x for x, _, _ in CASES] + [-0., sys.float_info.max, -sys.float_info.max]
    for sign in (-1, 1):
        for direction in (-math.inf, math.inf):
            x = sign * 2.5
            for _ in range(256):
                x = math.nextafter(x, direction)
                xs.append(x)
    xs.extend(rng.uniform(-5., 5.) for _ in range(4096))
    for x in xs:
        actual = probe(x)
        if actual != int(abs(Fraction(x)) > Fraction(5, 2)):
            raise SystemExit(f'wrong alarm count at {x.hex()}: {actual}')
    print(f'Generated monitor passed {len(xs)} exact-rational comparisons')
