# db.py
# functions for connecting to postgreSQL

import os
import asyncpg
import logging


class Database:
    """Class that represents a Database Object"""

    def __init__(self):
        self.db = None

    async def setup(self) -> None:
        current_host = os.getenv("DEV_HOST")
        db_user = os.getenv("DB_USER")
        db_pass = os.getenv("DB_PASS")
        db_name = os.getenv("DB_NAME")

        if current_host == "dietpi":
            db_params = {
                "host": os.getenv("DB_HOST_LOCAL"),
                "user": db_user,
                "password": db_pass,
                "database": db_name,
                "min_size": 10,
                "max_size": 20,
            }
        else:
            db_params = {
                "host": os.getenv("DB_HOST_REMOTE"),
                "port": int(os.getenv("DB_PORT")),
                "user": db_user,
                "password": db_pass,
                "database": db_name,
                "min_size": 10,
                "max_size": 20,
            }
        try:
            self.db = await asyncpg.create_pool(**db_params)
            logging.info("PostgreSQL - Database connection established")
        except asyncpg.exceptions.InterfaceError as e:
            logging.error(f"Interface error when connecting to PostgreSQL: {e}")
        except asyncpg.exceptions.PostgresError as e:
            logging.error(f"PostgreSQL error has occurred: {e}")
        except Exception as e:
            logging.error(f"Unexpected error: {e}")

    async def is_server_admin(self, discord_id: int) -> bool:
        """Checks if user has server_admin or bot_owner flag. bot_owner flag supersedes server_admin"""
        try:
            query = """SELECT bot_admin, server_admin FROM echo_admins WHERE discord_id = $1"""

            row = await self.db.fetchrow(query, discord_id)

            if row and (row["bot_admin"] or row["server_admin"]):
                return True
            else:
                return False
        except asyncpg.exceptions.PostgresError as e:
            logging.error(f"PostgreSQL error has occurred: {e}")
            return False
        # catchall
        except Exception as e:
            logging.error(f"Unexpected error has occurred: {e}")
            return False

    async def is_bot_owner(self, discord_id: int) -> bool:
        """check if user has the bot_owner flag allowing access to debug commands"""
        try:
            query = """SELECT bot_admin FROM echo_admins WHERE discord_id = $1"""

            row = await self.db.fetchrow(query, discord_id)

            if row and (row["bot_admin"]):
                return True
            else:
                return False
        except asyncpg.exceptions.PostgresError as e:
            logging.error(f"PostgreSQL error has occurred: {e}")
            return False
        # catchall
        except Exception as e:
            logging.error(f"Unexpected error has occurred: {e}")
            return False
