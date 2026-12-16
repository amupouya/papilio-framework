## Layered placement

Keep the shared feature root `src/<package>/apps/`. For a subject named
`<name>`, the starter places routes in `api/<name>.py`, public contracts in
`contracts/<name>.py`, data in `domain/<name>/data.py`, services in
`services/<name>.py`, Dishka wiring in `providers/<name>.py` and commands in
`cli/<name>.py`. Extend these layers in place. Keep process-wide setup in
`src/<package>/platform/`.
