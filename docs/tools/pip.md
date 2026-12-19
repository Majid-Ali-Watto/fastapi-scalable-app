# pip

Official URL: https://pip.pypa.io/en/stable/

## Why It Is Used

pip installs Python package dependencies into the application Docker image.

## Where It Appears

- `Dockerfile`
- `requirements.txt`

## Project Role

The Docker build upgrades pip and installs every pinned package from `requirements.txt` with `pip install --no-cache-dir -r requirements.txt`. This creates the Python runtime environment used by the FastAPI container.
