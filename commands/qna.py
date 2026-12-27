import discord
from discord.ext import commands

from constants import default_configs, default_flags
from settings import configs as conf
from utils import TICKET_ID_FILE, ensure_runtime_file


class QnaCommands(commands.Cog):

    def __init__(self, bot, logger, configs=None, flags=None):
        if bot is None or logger is None:
            raise ValueError("bot and logger are required")

        self.bot = bot
        self.logger = logger

        if configs is not None:
            self.configs = configs
        else:
            self.configs = default_configs()

        if flags is not None:
            self.flags = flags
        else:
            self.flags = default_flags()

    @commands.hybrid_command(
        name="clearqna",
        description="Delete all text channels in QNA_CATEGORY and clear ticket_id.txt",
        with_app_command=True,
    )
    @commands.has_any_role(conf["admin_role"])
    async def clear_qna(self, ctx):
        guild = ctx.guild
        if guild is None:
            await ctx.reply("This command can only be used in a server.")
            return

        qna_category_raw = self.configs.get("qna_category")
        if not qna_category_raw:
            self.logger.error("QNA_CATEGORY is not configured.")
            await ctx.reply("`QNA_CATEGORY` is not configured.")
            return

        try:
            qna_category_id = int(qna_category_raw)
        except ValueError:
            self.logger.error(f"Invalid QNA_CATEGORY ID: {qna_category_raw}")
            await ctx.reply("`QNA_CATEGORY` must be a valid integer ID.")
            return

        category = discord.utils.get(guild.categories, id=qna_category_id)
        if category is None:
            self.logger.error(f"Category ID {qna_category_id} not found.")
            await ctx.reply(f"Q&A category `{qna_category_id}` not found.")
            return

        await ctx.defer()
        self.logger.info(
            f"{ctx.author} triggered clearqna for category '{category.name}' ({category.id})."
        )

        deleted_count = 0
        failed_channels = []

        for channel in list(category.text_channels):
            try:
                self.logger.debug(
                    f"Deleting Q&A text channel '{channel.name}' ({channel.id})"
                )
                await channel.delete(reason=f"Cleared Q&A channels by {ctx.author}")
                deleted_count += 1
            except Exception as error:
                failed_channels.append(channel.name)
                self.logger.error(
                    f"Error deleting text channel '{channel.name}' ({channel.id})",
                    json_data=str(error),
                )

        ticket_cleared = False
        try:
            ticket_file = ensure_runtime_file(TICKET_ID_FILE)
            with ticket_file.open("w", encoding="utf-8") as f:
                f.write("")
            ticket_cleared = True
            self.logger.info("Cleared runtime/ticket_id.txt.")
        except Exception as error:
            self.logger.error(
                "Error clearing runtime/ticket_id.txt", json_data=str(error)
            )

        summary_lines = [
            f"Deleted **{deleted_count}** text channel(s) in **{category.name}**.",
            (
                "Cleared `runtime/ticket_id.txt`."
                if ticket_cleared
                else "Failed to clear `runtime/ticket_id.txt` (check logs)."
            ),
        ]
        if failed_channels:
            summary_lines.append(
                f"Failed to delete: {', '.join(failed_channels)}"
            )

        embed = discord.Embed(
            title="Q&A Cleanup Complete",
            description="\n".join(summary_lines),
            color=(
                discord.Color.green()
                if ticket_cleared and not failed_channels
                else discord.Color.orange()
            ),
        )

        try:
            await ctx.send(embed=embed)
        except (discord.NotFound, discord.HTTPException) as error:
            self.logger.warn(
                "Could not send clearqna summary message (invoking channel may have been deleted).",
                json_data=str(error),
            )
