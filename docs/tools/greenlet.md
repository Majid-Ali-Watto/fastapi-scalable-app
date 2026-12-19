# greenlet

Official URL: https://greenlet.readthedocs.io/en/stable/

## Why It Is Used

greenlet is installed because SQLAlchemy relies on it for parts of its async ORM integration.

## Where It Appears

- `requirements.txt`

## Project Role

The application does not call greenlet directly. It supports SQLAlchemy internals while the app uses async database sessions.
