#!/usr/bin/env python3
"""Check that a rendered image retained the source dimensions."""
import argparse
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('--input', required=True)
parser.add_argument('--output', required=True)
args = parser.parse_args()
with Image.open(args.input) as src, Image.open(args.output) as out:
    if src.size != out.size:
        raise SystemExit(f'FAIL dimensions: source={src.size}, output={out.size}')
    print(f'OK dimensions preserved: {src.size[0]}x{src.size[1]}')
