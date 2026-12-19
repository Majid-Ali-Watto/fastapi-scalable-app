# email-validator

Official URL: https://github.com/JoshData/python-email-validator

## Why It Is Used

email-validator validates email addresses used by Pydantic `EmailStr` fields.

## Where It Appears

- `requirements.txt`
- `app/modules/users/schemas.py`

## Project Role

The project installs `pydantic[email]`, which includes email-validator support. User schemas use `EmailStr` so create and update payloads reject invalid email formats before service logic runs.
