# Pydantic

Official URL: https://docs.pydantic.dev/latest/

## Why It Is Used

Pydantic defines request and response schemas for the API. It validates incoming JSON payloads and serializes outgoing responses.

## Where It Appears

- `requirements.txt`
- `app/modules/users/schemas.py`
- `app/modules/products/schemas.py`

## Project Role

Pydantic models define payloads such as user creation, user update, product creation, product update, and API response bodies.

The project installs `pydantic[email]` so `EmailStr` fields in user schemas can validate email addresses.
