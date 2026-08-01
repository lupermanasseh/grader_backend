This is a software solution that help secondary schools automate their academic grading process

## Authentication API

- `POST /api/auth/register/` registers a user with the custom user profile fields.
- `POST /api/auth/login/` accepts `username` and `password` and returns `access`
  and `refresh` tokens together with the user's `role`.
- `POST /api/auth/refresh/` accepts a `refresh` token and returns a new `access` token.
- `POST /api/auth/verify/` verifies an access or refresh token.
- `GET /api/auth/me/` returns the authenticated user's profile.
- `POST /api/auth/logout/` blacklists the authenticated user's refresh token.
