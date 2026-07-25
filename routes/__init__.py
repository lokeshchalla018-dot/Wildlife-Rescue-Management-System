"""
routes package
---------------
This package holds one Blueprint per functional area of the site:

- public.py  -> home, about, report, view/search/filter rescue requests
- admin.py   -> admin login, dashboard, request management, statistics

Blueprints keep each area's routes, and only that area's routes, in a
single focused file instead of one giant app.py with every @app.route.
"""
