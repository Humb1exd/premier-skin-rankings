#!/usr/bin/env python3
"""Fail-closed preflight for the hourly static snapshot publisher.

This preflight does not make requests. An approved collector must be developed
separately, with persistent quota accounting and proper Retry-After handling.
"""
import os

def require_int(name, minimum=1):
    val=os.environ.get(name,'')
    if not val.isdigit() or int(val)<minimum:
        raise SystemExit(f'Invalid {name}: expected an integer >= {minimum}')
    return int(val)

if os.environ.get('ENABLE_SKIN_COLLECTION') != 'false':
    raise SystemExit('REFUSED: live skin collection is not authorized/enabled in this workflow.')
per_run=require_int('API_MAX_REQUESTS_PER_RUN')
per_day=require_int('API_MAX_REQUESTS_PER_DAY')
per_min=require_int('API_MAX_REQUESTS_PER_MINUTE')
if per_run>100 or per_day>2400 or per_min>24 or per_run*24>per_day:
    raise SystemExit('REFUSED: request budget exceeds proposed hourly safety caps.')
print('SAFE: live CSGOPremier collection disabled; 0 API requests this run.')
print(f'Future collector design limits: <= {per_run} requests/run, <= {per_day}/day (UTC), <= {per_min}/minute.')
print('A persistent cross-run daily budget ledger and 429/Retry-After handling are required before enabling collection.')
