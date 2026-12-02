"""Require one account per email, regardless of letter case.

Revision ID: 0002_unique_user_email
Revises: 0001_initial
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_unique_user_email"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.create_index("ux_users_email_lower", "users", [sa.text("lower(email)")], unique=True)


def downgrade():
    op.drop_index("ux_users_email_lower", table_name="users")
