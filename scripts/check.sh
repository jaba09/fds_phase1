#!/bin/bash
set -eu
date -u
uptime
free -h
df -h .
vmstat 1 2 | tail -1
