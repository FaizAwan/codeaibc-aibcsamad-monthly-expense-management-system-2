"""Neutralised module.

The authentication system (register / login / logout / forgot-reset) was
removed from SpendWise. The app now runs on a single built-in account that
is resolved in app/security.py. This file is kept intentionally empty of
routes so old imports never break.
"""