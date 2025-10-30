import discord
from discord.ext import commands
from discord import ui
import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()
TOKEN = os.getenv("TOKEN")

# IDs fixos
ID_SERVIDOR = 1220517504695144558
CANAL_SOLICITAR_SET = 1220522113417613463
ID_CARGO_SOLDADO = 1283890474909696074
ID_CARGO_BOMBEIRO = 1245800560008106064

# Intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='.', intents=intents)

# Modal personalizado
class FormularioSolicitacao(discord.ui.Modal, title="Formulário de Recrutamento"):
    nome = discord.ui.TextInput(label="Nome da cidade", placeholder="Ex: Cidade Santa")
    jogador_id = discord.ui.TextInput(label="ID do jogador", placeholder="Ex: 123")
    nome_recrutador = discord.ui.TextInput(label="Nome do recrutador", placeholder="Ex: João")
    id_recrutador = discord.ui.TextInput(label="ID do recrutador", placeholder="Ex: 456")

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="✅ Solicitação Recebida",
            color=discord.Color.green(),
            description=f"""
**Cidade:** {self.nome.value}
**ID do jogador:** {self.jogador_id.value}
**Recrutador:** {self.nome_recrutador.value} (ID: {self.id_recrutador.value})
""")

        try:
            cargo_soldado = interaction.guild.get_role(ID_CARGO_SOLDADO)
            cargo_bombeiro = interaction.guild.get_role(ID_CARGO_BOMBEIRO)
            if cargo_soldado:
                await interaction.user.add_roles(cargo_soldado)
            if cargo_bombeiro:
                await interaction.user.add_roles(cargo_bombeiro)
        except Exception as e:
            print(f"Erro ao adicionar cargo: {e}")

        novo_apelido = f"⛑『SD』{interaction.user.name} | {self.jogador_id.value}"
        try:
            await interaction.user.edit(nick=novo_apelido)
        except discord.Forbidden:
            await interaction.response.send_message("❌ Sem permissão para alterar apelido!", ephemeral=True)
            return

        # Resposta privada
        await interaction.response.send_message(embed=embed, ephemeral=True)

        # Mensagem pública no canal
        await interaction.channel.send(
            f"🔰 **Novo recruta adicionado!**\n"
            f"👤 Jogador: `{novo_apelido}`\n"
            f"🧑‍🚒 Recrutador: `{self.nome_recrutador.value} ({self.id_recrutador.value})`"
        )

# Botão que abre o formulário
class BotaoSolicitacao(ui.View):
    @ui.button(label="Abrir Formulário", style=discord.ButtonStyle.green)
    async def abrir_formulario(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(FormularioSolicitacao())

# Comando para enviar a mensagem com botão
@bot.command()
async def solicitar(ctx):
    if ctx.channel.id != CANAL_SOLICITAR_SET:
        await ctx.send("❌ Este comando só pode ser usado no canal `solicitar-set`.")
        return

    view = BotaoSolicitacao()
    await ctx.send("Clique abaixo para abrir o formulário de recrutamento:", view=view)

@bot.event
async def on_ready():
    print(f"🤖 Bot está online como {bot.user}")

@bot.event
async def on_message(message):
    await bot.process_commands(message)

bot.run(TOKEN)
