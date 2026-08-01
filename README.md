This is a software solution that help secondary schools automate their academic grading process

## Authentication API

- `POST /api/auth/users/` registers a user with the custom user profile fields.
- `POST /api/auth/token/login/` accepts `username` and `password` and returns an
  `auth_token` together with the user's `role`.
- `POST /api/auth/token/logout/` invalidates the authenticated user's token.
