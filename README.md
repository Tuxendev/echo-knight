# Echo Knight

<p align="center">
  <img src="https://i.pinimg.com/550x/65/de/21/65de218fe1d3336f98817545750e6ca9.jpg" />
</p>

Brochat's Homebrewed Discord Bot





# Requirements

![PyPI - Python Version](https://img.shields.io/pypi/pyversions/discord.py) 
[![Lavalink Version](https://img.shields.io/badge/Lavalink-v4.0%2B-blue?color=%23FB7713)](https://lavalink.dev)

all dependencies can be found in requirements.txt

`pip install -r requirements.txt`

Echo Knight runs in docker below is an example docker-compose

```version: "3.8"

services:
  echo-knight:
    image: courscant.tuxen.dev/tux/echo-knight:latest
    container_name: echo-knight
    restart: unless-stopped
    volumes:
      - ./logs:/app/logs
    working_dir: /app
    environment:
      - PYTHONUNBUFFERED=1  #optional, but allows real-time python stdout
      - BOT_VERSION=${BOT_VERSION}
      - DISCORD_PREFIX=${DISCORD_PREFIX}
      - DISCORD_TOKEN=${DISCORD_TOKEN}
      - LAVALINK_URI=${LAVALINK_URI}
      - DB_HOST=${DB_HOST}
      - DB_PORT=${DB_PORT}
      - DB_USER=${DB_USER}
      - DB_PASS=${DB_PASS}
      - DB_NAME=${DB_NAME}
```

### Environment Variables

DISCORD_PREFIX - sets command prefix

DISCORD_TOKEN - discord token

LAVALINK_URI - uri in host:port (i.e. 0.0.0.0:0000)

DB_HOST - postgres hostname/ip

DB_PORT - postgres port

DB_USER - postgres user

DB_PASS - postgres pass

DB_NAME - postgres db name