"""Initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSON

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create enum types first
    op.execute("CREATE TYPE itemstatus AS ENUM ('pending','processing','analyzed','listed','exported','archived')")
    op.execute("CREATE TYPE searchsource AS ENUM ('ebay_active','ebay_sold','retail','manual')")
    op.execute("CREATE TYPE searchstatus AS ENUM ('pending','running','completed','failed')")
    op.execute("CREATE TYPE conditionenum AS ENUM ('new','like_new','good','fair','poor')")
    op.execute("CREATE TYPE exportstatus AS ENUM ('draft','queued','exported')")
    op.execute("CREATE TYPE exportbatchstatus AS ENUM ('pending','completed','failed')")

    # export_batches (no FK dependencies)
    op.create_table(
        "export_batches",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.Column("export_path", sa.String(500), nullable=False, server_default=""),
        sa.Column("row_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("template_used", sa.String(255), nullable=False, server_default=""),
        sa.Column("status", sa.Enum("pending", "completed", "failed", name="exportbatchstatus"), nullable=False, server_default="pending"),
    )

    # items
    op.create_table(
        "items",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.Column("status", sa.Enum("pending", "processing", "analyzed", "listed", "exported", "archived", name="itemstatus"), nullable=False, server_default="pending"),
        sa.Column("raw_description", sa.Text(), nullable=True),
        sa.Column("extracted_title", sa.String(200), nullable=True),
        sa.Column("extracted_brand", sa.String(100), nullable=True),
        sa.Column("extracted_model", sa.String(100), nullable=True),
        sa.Column("extracted_condition", sa.String(50), nullable=True),
        sa.Column("estimated_category", sa.String(100), nullable=True),
        sa.Column("ai_confidence", sa.Float(), nullable=True),
    )

    # photos
    op.create_table(
        "photos",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.Column("item_id", UUID(as_uuid=True), sa.ForeignKey("items.id", ondelete="CASCADE"), nullable=False),
        sa.Column("file_path", sa.String(500), nullable=False),
        sa.Column("processed_path", sa.String(500), nullable=True),
        sa.Column("original_filename", sa.String(255), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("metadata_json", JSON, nullable=True),
    )
    op.create_index("ix_photos_item_id", "photos", ["item_id"])

    # comp_searches
    op.create_table(
        "comp_searches",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.Column("item_id", UUID(as_uuid=True), sa.ForeignKey("items.id", ondelete="CASCADE"), nullable=False),
        sa.Column("search_query", sa.String(500), nullable=False),
        sa.Column("source", sa.Enum("ebay_active", "ebay_sold", "retail", "manual", name="searchsource"), nullable=False),
        sa.Column("status", sa.Enum("pending", "running", "completed", "failed", name="searchstatus"), nullable=False, server_default="pending"),
    )
    op.create_index("ix_comp_searches_item_id", "comp_searches", ["item_id"])

    # comp_results
    op.create_table(
        "comp_results",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.Column("comp_search_id", UUID(as_uuid=True), sa.ForeignKey("comp_searches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("shipping", sa.Numeric(10, 2), nullable=True),
        sa.Column("sold_status", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("source_url", sa.String(1000), nullable=True),
        sa.Column("source_name", sa.String(100), nullable=False),
    )
    op.create_index("ix_comp_results_comp_search_id", "comp_results", ["comp_search_id"])

    # deal_analyses
    op.create_table(
        "deal_analyses",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.Column("item_id", UUID(as_uuid=True), sa.ForeignKey("items.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("estimated_market_value", sa.Numeric(10, 2), nullable=True),
        sa.Column("recommended_listing_price", sa.Numeric(10, 2), nullable=True),
        sa.Column("estimated_profit", sa.Numeric(10, 2), nullable=True),
        sa.Column("max_buy_price", sa.Numeric(10, 2), nullable=True),
        sa.Column("deal_score", sa.Float(), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=True),
        sa.Column("reasoning", sa.Text(), nullable=True),
        sa.Column("comp_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_index("ix_deal_analyses_item_id", "deal_analyses", ["item_id"])

    # generated_listings
    op.create_table(
        "generated_listings",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.Column("item_id", UUID(as_uuid=True), sa.ForeignKey("items.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("generated_title", sa.String(80), nullable=False),
        sa.Column("generated_description", sa.Text(), nullable=False),
        sa.Column("generated_price", sa.Numeric(10, 2), nullable=False),
        sa.Column("category", sa.String(100), nullable=False),
        sa.Column("condition", sa.Enum("new", "like_new", "good", "fair", "poor", name="conditionenum"), nullable=False),
        sa.Column("tags", ARRAY(sa.String()), nullable=False, server_default="{}"),
        sa.Column("shipping_notes", sa.Text(), nullable=True),
        sa.Column("pickup_notes", sa.Text(), nullable=True),
        sa.Column("export_status", sa.Enum("draft", "queued", "exported", name="exportstatus"), nullable=False, server_default="draft"),
        sa.Column("user_edited", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("export_batch_id", UUID(as_uuid=True), sa.ForeignKey("export_batches.id", ondelete="SET NULL"), nullable=True),
    )
    op.create_index("ix_generated_listings_item_id", "generated_listings", ["item_id"])
    op.create_index("ix_generated_listings_export_batch_id", "generated_listings", ["export_batch_id"])


def downgrade() -> None:
    op.drop_table("generated_listings")
    op.drop_table("deal_analyses")
    op.drop_table("comp_results")
    op.drop_table("comp_searches")
    op.drop_table("photos")
    op.drop_table("items")
    op.drop_table("export_batches")

    op.execute("DROP TYPE IF EXISTS exportstatus")
    op.execute("DROP TYPE IF EXISTS conditionenum")
    op.execute("DROP TYPE IF EXISTS searchstatus")
    op.execute("DROP TYPE IF EXISTS searchsource")
    op.execute("DROP TYPE IF EXISTS itemstatus")
    op.execute("DROP TYPE IF EXISTS exportbatchstatus")
