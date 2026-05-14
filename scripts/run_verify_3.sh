#!/bin/bash
for MODE in vector graph hybrid; do
  ./scripts/run_verify_one.sh cyclical_movement "${MODE}"
done
