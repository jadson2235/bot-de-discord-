import discord
from discord.ext import commands
from discord import ui, ButtonStyle
import json
import os
from datetime import datetime

# ================= CONFIG =================
TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

ARQUIVO = "registros.json"

# ================= BANCO =================
def carregar():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def salvar(user_id, dados):
    db = carregar()
    db[str(user_id)] = dados
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

# ================= MODAL =================
class RegistroModal(ui.Modal, title="📋 Formulário de Registro"):

    nome = ui.TextInput(label="Nome completo")
    idade = ui.TextInput(label="Idade")
    id_membro = ui.TextInput(label="ID único")

    async def on_submit(self, interaction: discord.Interaction):
        db = carregar()

        if str(interaction.user.id) in db:
            return await interaction.response.send_message("❌ Você já está registrado.", ephemeral=True)

        try:
            idade = int(self.idade.value)
            if idade < 13:
                return await interaction.response.send_message("❌ Idade mínima: 13", ephemeral=True)
        except:
            return await interaction.response.send_message("❌ Idade inválida", ephemeral=True)

        salvar(interaction.user.id, {
            "nome": self.nome.value,
            "idade": idade,
            "id": self.id_membro.value,
            "data": datetime.now().strftime("%d/%m/%Y")
        })

        cargo = discord.utils.get(interaction.guild.roles, name="Registrado")
        if cargo:
            await interaction.user.add_roles(cargo)

        embed = discord.Embed(
            title="✅ Registro concluído",
            description=f"Bem-vindo {interaction.user.mention}",
            color=discord.Color.green()
        )
        embed.add_field(name="Nome", value=self.nome.value)
        embed.add_field(name="ID", value=self.id_membro.value)
        embed.add_field(name="Idade", value=str(idade))

        await interaction.response.send_message(embed=embed)

# ================= BOTÕES =================
class ViewRegistro(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Registrar", style=ButtonStyle.green)
    async def registrar(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(RegistroModal())

    @ui.button(label="Verificar", style=ButtonStyle.gray)
    async def verificar(self, interaction: discord.Interaction, button: ui.Button):
        db = carregar()
        dados = db.get(str(interaction.user.id))

        if dados:
            await interaction.response.send_message(
                f"✅ Registrado como **{dados['nome']}**", ephemeral=True
            )
        else:
            await interaction.response.send_message(
                "❌ Você não está registrado", ephemeral=True
            )

# ================= COMANDO =================
@bot.command()
@commands.has_permissions(administrator=True)
async def registro(ctx):
    embed = discord.Embed(
        title="📌 Sistema de Registro",
        description="Clique no botão abaixo para se registrar",
        color=discord.Color.blue()
    )

    await ctx.send(embed=embed, view=ViewRegistro())

# ================= EVENTOS =================
@bot.event
async def on_ready():
    print(f"✅ Bot online: {bot.user}")

# ================= START =================
if not TOKEN:
    print("❌ TOKEN não encontrado!")
else:
    bot.run(TOKEN)