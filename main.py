# This code is based on the following example:
# https://discordpy.readthedocs.io/en/stable/quickstart.html#a-minimal-bot

import os
import discord
from discord import app_commands
from discord.ext import commands
from datetime import timedelta, datetime
import re
import json
import asyncio

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix='!', intents=intents)


@bot.event
async def on_ready():
    print(f'Bot connesso come {bot.user.name} (ID: {bot.user.id})')
    try:
        synced = await bot.tree.sync()
        print(f'Sincronizzati {len(synced)} comandi slash')
    except Exception as e:
        print(f'Errore nella sincronizzazione dei comandi: {e}')


@bot.event
async def on_guild_join(guild):
    """Crea automaticamente i ruoli dello staff quando il bot entra in un server"""
    print(f'Bot aggiunto al server: {guild.name} (ID: {guild.id})')
    
    staff_roles = [
        {
            "name": "Owner",
            "color": discord.Color.from_rgb(255, 0, 0),
            "permissions": discord.Permissions.all(),
            "description": "Ore minime in 14 giorni: N/A\nTutto, letteralmente tutto."
        },
        {
            "name": "Major Admin",
            "color": discord.Color.from_rgb(255, 85, 0),
            "permissions": discord.Permissions(
                administrator=True,
                manage_guild=True,
                manage_roles=True,
                manage_channels=True,
                kick_members=True,
                ban_members=True,
                manage_messages=True,
                mention_everyone=True,
                mute_members=True,
                deafen_members=True,
                move_members=True
            ),
            "description": "Ore minime in 14 giorni: 5h\nPartecipazione minore alla gestione di ds; Organizzazione delle riunioni dello Staff; Organizzazione di Eventi."
        },
        {
            "name": "Admin",
            "color": discord.Color.from_rgb(255, 140, 0),
            "permissions": discord.Permissions(
                manage_guild=True,
                manage_roles=True,
                manage_channels=True,
                kick_members=True,
                ban_members=True,
                manage_messages=True,
                mention_everyone=True,
                mute_members=True,
                deafen_members=True,
                move_members=True
            ),
            "description": "Ore minime in 14 giorni: 6h\nPartecipazione alla gestione; Aiutare nella gestione il Major Admin; Organizzazione di Eventi; Possibilità di fare i Provini."
        },
        {
            "name": "Head Mod",
            "color": discord.Color.from_rgb(0, 170, 255),
            "permissions": discord.Permissions(
                kick_members=True,
                ban_members=True,
                manage_messages=True,
                mute_members=True,
                deafen_members=True,
                move_members=True,
                moderate_members=True
            ),
            "description": "Ore minime in 14 giorni: 7h\nPossibilità di organizzare Eventi in autonomia; tutto quello che possono fare i mod."
        },
        {
            "name": "Mod",
            "color": discord.Color.from_rgb(85, 170, 255),
            "permissions": discord.Permissions(
                kick_members=True,
                ban_members=True,
                manage_messages=True,
                mute_members=True,
                moderate_members=True
            ),
            "description": "Ore minime in 14 giorni: 8h\nPossibilità di organizzare Eventi sotto la supervisione di un Admin+; Possibilità di eseguire i ban e unwarn/unmute e possono fare i perma ban(50y)."
        },
        {
            "name": "Helper",
            "color": discord.Color.from_rgb(0, 255, 127),
            "permissions": discord.Permissions(
                manage_messages=True,
                mute_members=True,
                moderate_members=True
            ),
            "description": "Ore minime in 14 giorni: 7h\nOccuparsi del grosso della moderazione; Possibilità di mettere in timeout fino ad 1d; Possibilità di mutare."
        },
        {
            "name": "Trial",
            "color": discord.Color.from_rgb(150, 255, 150),
            "permissions": discord.Permissions(
                manage_messages=True,
                moderate_members=True
            ),
            "description": "Ore minime in 14 giorni: 8h\nAiutare nella moderazione ed imparare a moderare ds. Gestire i ticket per i report non i unwarn/unmute. Possono mettere in timeout solo per 1h."
        }
    ]
    
    try:
        created_roles = []
        for role_data in staff_roles:
            existing_role = discord.utils.get(guild.roles, name=role_data["name"])
            
            if existing_role:
                print(f'Ruolo "{role_data["name"]}" già esistente, salto la creazione.')
                continue
            
            role = await guild.create_role(
                name=role_data["name"],
                color=role_data["color"],
                permissions=role_data["permissions"],
                reason="Creazione automatica ruoli staff da bot"
            )
            created_roles.append(role.name)
            print(f'✅ Ruolo "{role.name}" creato con successo')
        
        if created_roles:
            print(f'Creazione ruoli completata! Ruoli creati: {", ".join(created_roles)}')
        else:
            print('Nessun ruolo creato (tutti già esistenti)')
            
    except discord.Forbidden:
        print(f'❌ Errore: il bot non ha i permessi per creare ruoli nel server {guild.name}')
    except Exception as e:
        print(f'❌ Errore durante la creazione dei ruoli: {e}')


def parse_duration(duration_str):
    """Converte una stringa di durata (es. '1h', '30m', '7d') in secondi"""
    duration_str = duration_str.lower().strip()
    
    time_units = {
        's': 1,
        'm': 60,
        'h': 3600,
        'd': 86400,
        'w': 604800
    }
    
    match = re.match(r'^(\d+)([smhdw])$', duration_str)
    if not match:
        return None
    
    value, unit = match.groups()
    return int(value) * time_units[unit]


@bot.tree.command(name="ban", description="Banna un utente dal server")
@app_commands.describe(
    player="L'utente da bannare",
    reason="Motivo del ban",
    duration="Durata del ban (es. 1h, 30m, 7d, permanent)"
)
async def ban_command(
    interaction: discord.Interaction,
    player: discord.Member,
    reason: str,
    duration: str
):
    if not interaction.user.guild_permissions.ban_members:
        await interaction.response.send_message(
            "❌ Non hai i permessi necessari per usare questo comando!",
            ephemeral=True
        )
        return
    
    if player.id == interaction.user.id:
        await interaction.response.send_message(
            "❌ Non puoi bannare te stesso!",
            ephemeral=True
        )
        return
    
    if player.top_role >= interaction.user.top_role and interaction.user.id != interaction.guild.owner_id:
        await interaction.response.send_message(
            "❌ Non puoi bannare qualcuno con un ruolo uguale o superiore al tuo!",
            ephemeral=True
        )
        return
    
    duration_lower = duration.lower().strip()
    
    if duration_lower in ['permanent', 'permanente', 'perm']:
        duration_seconds = None
        duration_text = "permanente"
    else:
        duration_seconds = parse_duration(duration)
        if duration_seconds is None:
            await interaction.response.send_message(
                "❌ Formato durata non valido! Usa: 1s, 30m, 1h, 7d, 1w oppure 'permanent'",
                ephemeral=True
            )
            return
        duration_text = duration
    
    try:
        embed = discord.Embed(
            title="🔨 Utente Bannato",
            color=discord.Color.red(),
            description=f"**Utente:** {player.mention} ({player.name})\n"
                       f"**Motivo:** {reason}\n"
                       f"**Durata:** {duration_text}\n"
                       f"**Bannato da:** {interaction.user.mention}"
        )
        
        try:
            dm_embed = discord.Embed(
                title="Sei stato bannato",
                color=discord.Color.red(),
                description=f"Sei stato bannato da **{interaction.guild.name}**\n\n"
                           f"**Motivo:** {reason}\n"
                           f"**Durata:** {duration_text}"
            )
            await player.send(embed=dm_embed)
        except:
            pass
        
        ban_reason = f"{reason} | Bannato da: {interaction.user.name} | Durata: {duration_text}"
        await player.ban(reason=ban_reason, delete_message_days=0)
        
        await interaction.response.send_message(embed=embed)
        
        if duration_seconds:
            await interaction.followup.send(
                f"⏰ Nota: Il ban temporaneo scadrà dopo {duration_text}. "
                f"Per ora devi sbannare manualmente dopo questo periodo.",
                ephemeral=True
            )
        
    except discord.Forbidden:
        await interaction.response.send_message(
            "❌ Non ho i permessi per bannare questo utente!",
            ephemeral=True
        )
    except Exception as e:
        await interaction.response.send_message(
            f"❌ Errore durante il ban: {str(e)}",
            ephemeral=True
        )


STRIKES_FILE = "staff_strikes.json"
WARNS_FILE = "user_warns.json"
STAFF_ROLES_HIERARCHY = ["Trial", "Helper", "Mod", "Head Mod", "Admin", "Major Admin", "Owner"]
MUTED_ROLE_NAME = "Mutato"


def load_strikes():
    """Carica gli strike dal file JSON"""
    if not os.path.exists(STRIKES_FILE):
        return {}
    try:
        with open(STRIKES_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}


def save_strikes(strikes_data):
    """Salva gli strike nel file JSON"""
    with open(STRIKES_FILE, 'w') as f:
        json.dump(strikes_data, f, indent=2)


def add_strike(guild_id, user_id, reason, issued_by):
    """Aggiunge uno strike a un utente"""
    strikes = load_strikes()
    guild_key = str(guild_id)
    user_key = str(user_id)
    
    if guild_key not in strikes:
        strikes[guild_key] = {}
    
    if user_key not in strikes[guild_key]:
        strikes[guild_key][user_key] = []
    
    strike_data = {
        "reason": reason,
        "issued_by": issued_by,
        "timestamp": datetime.now().isoformat()
    }
    
    strikes[guild_key][user_key].append(strike_data)
    save_strikes(strikes)
    
    return len(strikes[guild_key][user_key])


def get_strike_count(guild_id, user_id):
    """Ottiene il numero di strike di un utente"""
    strikes = load_strikes()
    guild_key = str(guild_id)
    user_key = str(user_id)
    
    if guild_key in strikes and user_key in strikes[guild_key]:
        return len(strikes[guild_key][user_key])
    return 0


def is_staff_role(role_name):
    """Verifica se un ruolo è uno staff role"""
    return role_name in STAFF_ROLES_HIERARCHY


def get_demoted_role(current_role_name, guild):
    """Ottiene il ruolo di un livello inferiore nella gerarchia"""
    if current_role_name not in STAFF_ROLES_HIERARCHY:
        return None
    
    current_index = STAFF_ROLES_HIERARCHY.index(current_role_name)
    if current_index == 0:
        return None
    
    demoted_role_name = STAFF_ROLES_HIERARCHY[current_index - 1]
    return discord.utils.get(guild.roles, name=demoted_role_name)


def can_use_strike(member):
    """Verifica se un membro può usare il comando strike (Owner o Major Admin)"""
    if member.guild.owner_id == member.id:
        return True
    
    for role in member.roles:
        if role.name in ["Owner", "Major Admin"]:
            return True
    return False


@bot.tree.command(name="strike", description="Sanziona un membro dello staff")
@app_commands.describe(
    staffer="Lo staffer da sanzionare",
    reason="Motivo dello strike"
)
async def strike_command(
    interaction: discord.Interaction,
    staffer: discord.Member,
    reason: str
):
    if not can_use_strike(interaction.user):
        await interaction.response.send_message(
            "❌ Solo Owner e Major Admin possono usare questo comando!",
            ephemeral=True
        )
        return
    
    if staffer.id == interaction.user.id:
        await interaction.response.send_message(
            "❌ Non puoi dare uno strike a te stesso!",
            ephemeral=True
        )
        return
    
    staff_roles = [role for role in staffer.roles if is_staff_role(role.name)]
    
    if not staff_roles:
        await interaction.response.send_message(
            "❌ Questo utente non ha un ruolo dello staff!",
            ephemeral=True
        )
        return
    
    staff_role = max(
        staff_roles,
        key=lambda r: STAFF_ROLES_HIERARCHY.index(r.name) if r.name in STAFF_ROLES_HIERARCHY else -1
    )
    
    strike_count = add_strike(
        interaction.guild.id,
        staffer.id,
        reason,
        interaction.user.name
    )
    
    embed = discord.Embed(
        title="⚠️ Strike Assegnato",
        color=discord.Color.orange(),
        description=f"**Staffer:** {staffer.mention} ({staffer.name})\n"
                   f"**Motivo:** {reason}\n"
                   f"**Strike totali:** {strike_count}/3\n"
                   f"**Assegnato da:** {interaction.user.mention}"
    )
    
    try:
        dm_embed = discord.Embed(
            title="⚠️ Hai ricevuto uno Strike",
            color=discord.Color.orange(),
            description=f"Hai ricevuto uno strike in **{interaction.guild.name}**\n\n"
                       f"**Motivo:** {reason}\n"
                       f"**Strike totali:** {strike_count}/3\n"
                       f"**Assegnato da:** {interaction.user.name}"
        )
        
        if strike_count >= 3:
            dm_embed.description += "\n\n🔻 **Hai raggiunto 3 strike e verrai retrocesso!**"
        
        await staffer.send(embed=dm_embed)
    except:
        pass
    
    if strike_count >= 3:
        demoted_role = get_demoted_role(staff_role.name, interaction.guild)
        
        if demoted_role:
            try:
                await staffer.remove_roles(staff_role, reason=f"Retrocessione per 3 strike - {reason}")
                await staffer.add_roles(demoted_role, reason=f"Retrocessione per 3 strike - {reason}")
                
                embed.add_field(
                    name="🔻 Retrocessione Automatica",
                    value=f"{staffer.mention} è stato retrocesso da **{staff_role.name}** a **{demoted_role.name}** per aver raggiunto 3 strike.",
                    inline=False
                )
                embed.color = discord.Color.red()
                
                strikes = load_strikes()
                guild_key = str(interaction.guild.id)
                user_key = str(staffer.id)
                strikes[guild_key][user_key] = []
                save_strikes(strikes)
                
                embed.set_footer(text="Gli strike sono stati azzerati dopo la retrocessione.")
                
            except discord.Forbidden:
                embed.add_field(
                    name="❌ Errore",
                    value="Non ho i permessi per modificare i ruoli di questo utente!",
                    inline=False
                )
            except Exception as e:
                embed.add_field(
                    name="❌ Errore",
                    value=f"Errore durante la retrocessione: {str(e)}",
                    inline=False
                )
        else:
            embed.add_field(
                name="⚠️ Attenzione",
                value=f"{staffer.mention} ha raggiunto 3 strike ma è già al ruolo più basso (**{staff_role.name}**).",
                inline=False
            )
    
    await interaction.response.send_message(embed=embed)


def load_warns():
    """Carica i warn dal file JSON"""
    if not os.path.exists(WARNS_FILE):
        return {}
    try:
        with open(WARNS_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}


def save_warns(warns_data):
    """Salva i warn nel file JSON"""
    with open(WARNS_FILE, 'w') as f:
        json.dump(warns_data, f, indent=2)


def add_warn(guild_id, user_id, reason, issued_by):
    """Aggiunge un warn a un utente"""
    warns = load_warns()
    guild_key = str(guild_id)
    user_key = str(user_id)
    
    if guild_key not in warns:
        warns[guild_key] = {}
    
    if user_key not in warns[guild_key]:
        warns[guild_key][user_key] = []
    
    warn_data = {
        "reason": reason,
        "issued_by": issued_by,
        "timestamp": datetime.now().isoformat()
    }
    
    warns[guild_key][user_key].append(warn_data)
    save_warns(warns)
    
    return len(warns[guild_key][user_key])


def get_warn_count(guild_id, user_id):
    """Ottiene il numero di warn di un utente"""
    warns = load_warns()
    guild_key = str(guild_id)
    user_key = str(user_id)
    
    if guild_key in warns and user_key in warns[guild_key]:
        return len(warns[guild_key][user_key])
    return 0


def remove_warn(guild_id, user_id):
    """Rimuove un warn da un utente"""
    warns = load_warns()
    guild_key = str(guild_id)
    user_key = str(user_id)
    
    if guild_key in warns and user_key in warns[guild_key]:
        if warns[guild_key][user_key]:
            warns[guild_key][user_key].pop()
            save_warns(warns)
            return True
    return False


def clear_all_warns(guild_id, user_id):
    """Rimuove tutti i warn di un utente"""
    warns = load_warns()
    guild_key = str(guild_id)
    user_key = str(user_id)
    
    if guild_key in warns and user_key in warns[guild_key]:
        count = len(warns[guild_key][user_key])
        warns[guild_key][user_key] = []
        save_warns(warns)
        return count
    return 0


@bot.tree.command(name="warn", description="Avvisa un utente per comportamento scorretto")
@app_commands.describe(
    user="L'utente da avvisare",
    reason="Motivo del warn"
)
async def warn_command(
    interaction: discord.Interaction,
    user: discord.Member,
    reason: str
):
    if not any(role.name in ["Helper", "Mod", "Head Mod", "Admin", "Major Admin", "Owner"] for role in interaction.user.roles):
        await interaction.response.send_message(
            "❌ Non hai i permessi necessari per usare questo comando!",
            ephemeral=True
        )
        return
    
    if user.id == interaction.user.id:
        await interaction.response.send_message(
            "❌ Non puoi warnare te stesso!",
            ephemeral=True
        )
        return
    
    if user.bot:
        await interaction.response.send_message(
            "❌ Non puoi warnare un bot!",
            ephemeral=True
        )
        return
    
    warn_count = add_warn(
        interaction.guild.id,
        user.id,
        reason,
        interaction.user.name
    )
    
    embed = discord.Embed(
        title="⚠️ Warn Assegnato",
        color=discord.Color.orange(),
        description=f"**Utente:** {user.mention} ({user.name})\n"
                   f"**Motivo:** {reason}\n"
                   f"**Warn totali:** {warn_count}\n"
                   f"**Assegnato da:** {interaction.user.mention}"
    )
    
    try:
        dm_embed = discord.Embed(
            title="⚠️ Hai ricevuto un Warning",
            color=discord.Color.orange(),
            description=f"Hai ricevuto un warning in **{interaction.guild.name}**\n\n"
                       f"**Motivo:** {reason}\n"
                       f"**Warn totali:** {warn_count}\n"
                       f"**Assegnato da:** {interaction.user.name}\n\n"
                       f"Puoi aprire un ticket per richiedere la rimozione del warn se pensi sia ingiusto."
        )
        await user.send(embed=dm_embed)
    except:
        pass
    
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="unwarn", description="Rimuove un warn da un utente")
@app_commands.describe(
    user="L'utente a cui rimuovere il warn",
    all_warns="Se True, rimuove tutti i warn (default: rimuove solo 1)"
)
async def unwarn_command(
    interaction: discord.Interaction,
    user: discord.Member,
    all_warns: bool = False
):
    if not any(role.name in ["Mod", "Head Mod", "Admin", "Major Admin", "Owner"] for role in interaction.user.roles):
        await interaction.response.send_message(
            "❌ Solo Mod+ possono rimuovere warn!",
            ephemeral=True
        )
        return
    
    if all_warns:
        count = clear_all_warns(interaction.guild.id, user.id)
        if count > 0:
            embed = discord.Embed(
                title="✅ Warn Rimossi",
                color=discord.Color.green(),
                description=f"Tutti i {count} warn di {user.mention} sono stati rimossi.\n"
                           f"**Rimossi da:** {interaction.user.mention}"
            )
            try:
                dm_embed = discord.Embed(
                    title="✅ Warn Rimossi",
                    color=discord.Color.green(),
                    description=f"Tutti i tuoi warn sono stati rimossi in **{interaction.guild.name}**\n\n"
                               f"**Rimosso da:** {interaction.user.name}"
                )
                await user.send(embed=dm_embed)
            except:
                pass
        else:
            embed = discord.Embed(
                title="ℹ️ Nessun Warn",
                color=discord.Color.blue(),
                description=f"{user.mention} non ha warn attivi."
            )
    else:
        if remove_warn(interaction.guild.id, user.id):
            remaining = get_warn_count(interaction.guild.id, user.id)
            embed = discord.Embed(
                title="✅ Warn Rimosso",
                color=discord.Color.green(),
                description=f"Un warn è stato rimosso da {user.mention}.\n"
                           f"**Warn rimanenti:** {remaining}\n"
                           f"**Rimosso da:** {interaction.user.mention}"
            )
            try:
                dm_embed = discord.Embed(
                    title="✅ Warn Rimosso",
                    color=discord.Color.green(),
                    description=f"Un warn è stato rimosso in **{interaction.guild.name}**\n\n"
                               f"**Rimosso da:** {interaction.user.name}"
                )
                await user.send(embed=dm_embed)
            except:
                pass
        else:
            embed = discord.Embed(
                title="ℹ️ Nessun Warn",
                color=discord.Color.blue(),
                description=f"{user.mention} non ha warn da rimuovere."
            )
    
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="mute", description="Muta un utente assegnandogli il ruolo Mutato")
@app_commands.describe(
    user="L'utente da mutare",
    reason="Motivo del mute"
)
async def mute_command(
    interaction: discord.Interaction,
    user: discord.Member,
    reason: str
):
    if not any(role.name in ["Helper", "Mod", "Head Mod", "Admin", "Major Admin", "Owner"] for role in interaction.user.roles):
        await interaction.response.send_message(
            "❌ Non hai i permessi necessari per usare questo comando!",
            ephemeral=True
        )
        return
    
    if user.id == interaction.user.id:
        await interaction.response.send_message(
            "❌ Non puoi mutare te stesso!",
            ephemeral=True
        )
        return
    
    if user.bot:
        await interaction.response.send_message(
            "❌ Non puoi mutare un bot!",
            ephemeral=True
        )
        return
    
    muted_role = discord.utils.get(interaction.guild.roles, name=MUTED_ROLE_NAME)
    
    if not muted_role:
        await interaction.response.send_message(
            f"❌ Il ruolo '{MUTED_ROLE_NAME}' non esiste! Crealo prima di usare questo comando.",
            ephemeral=True
        )
        return
    
    if muted_role in user.roles:
        await interaction.response.send_message(
            f"❌ {user.mention} è già mutato!",
            ephemeral=True
        )
        return
    
    try:
        await user.add_roles(muted_role, reason=f"Mutato da {interaction.user.name}: {reason}")
        
        embed = discord.Embed(
            title="🔇 Utente Mutato",
            color=discord.Color.red(),
            description=f"**Utente:** {user.mention} ({user.name})\n"
                       f"**Motivo:** {reason}\n"
                       f"**Mutato da:** {interaction.user.mention}"
        )
        
        try:
            dm_embed = discord.Embed(
                title="🔇 Sei stato mutato",
                color=discord.Color.red(),
                description=f"Sei stato mutato in **{interaction.guild.name}**\n\n"
                           f"**Motivo:** {reason}\n"
                           f"**Mutato da:** {interaction.user.name}\n\n"
                           f"Puoi aprire un ticket nel canale unwarn/unmute per richiedere la rimozione del mute."
            )
            await user.send(embed=dm_embed)
        except:
            pass
        
        await interaction.response.send_message(embed=embed)
        
    except discord.Forbidden:
        await interaction.response.send_message(
            "❌ Non ho i permessi per assegnare ruoli a questo utente!",
            ephemeral=True
        )
    except Exception as e:
        await interaction.response.send_message(
            f"❌ Errore durante il mute: {str(e)}",
            ephemeral=True
        )


@bot.tree.command(name="unmute", description="Rimuove il mute da un utente")
@app_commands.describe(
    user="L'utente da smutare"
)
async def unmute_command(
    interaction: discord.Interaction,
    user: discord.Member
):
    if not any(role.name in ["Helper", "Mod", "Head Mod", "Admin", "Major Admin", "Owner"] for role in interaction.user.roles):
        await interaction.response.send_message(
            "❌ Non hai i permessi necessari per usare questo comando!",
            ephemeral=True
        )
        return
    
    muted_role = discord.utils.get(interaction.guild.roles, name=MUTED_ROLE_NAME)
    
    if not muted_role:
        await interaction.response.send_message(
            f"❌ Il ruolo '{MUTED_ROLE_NAME}' non esiste!",
            ephemeral=True
        )
        return
    
    if muted_role not in user.roles:
        await interaction.response.send_message(
            f"❌ {user.mention} non è mutato!",
            ephemeral=True
        )
        return
    
    try:
        await user.remove_roles(muted_role, reason=f"Smutato da {interaction.user.name}")
        
        embed = discord.Embed(
            title="🔊 Utente Smutato",
            color=discord.Color.green(),
            description=f"**Utente:** {user.mention} ({user.name})\n"
                       f"**Smutato da:** {interaction.user.mention}"
        )
        
        try:
            dm_embed = discord.Embed(
                title="🔊 Sei stato smutato",
                color=discord.Color.green(),
                description=f"Il tuo mute è stato rimosso in **{interaction.guild.name}**\n\n"
                           f"**Rimosso da:** {interaction.user.name}"
            )
            await user.send(embed=dm_embed)
        except:
            pass
        
        await interaction.response.send_message(embed=embed)
        
    except discord.Forbidden:
        await interaction.response.send_message(
            "❌ Non ho i permessi per rimuovere ruoli da questo utente!",
            ephemeral=True
        )
    except Exception as e:
        await interaction.response.send_message(
            f"❌ Errore durante l'unmute: {str(e)}",
            ephemeral=True
        )


@bot.tree.command(name="ticket", description="Apre un ticket per segnalazioni o richieste")
@app_commands.describe(
    type="Tipo di ticket",
    description="Descrizione del ticket"
)
@app_commands.choices(type=[
    app_commands.Choice(name="Segnalazione Utente", value="report"),
    app_commands.Choice(name="Richiesta Unwarn", value="unwarn"),
    app_commands.Choice(name="Richiesta Unmute", value="unmute"),
    app_commands.Choice(name="Altro", value="other")
])
async def ticket_command(
    interaction: discord.Interaction,
    type: app_commands.Choice[str],
    description: str
):
    category_name = "📩 TICKETS"
    category = discord.utils.get(interaction.guild.categories, name=category_name)
    
    if not category:
        try:
            category = await interaction.guild.create_category(category_name)
        except discord.Forbidden:
            await interaction.response.send_message(
                "❌ Non ho i permessi per creare categorie!",
                ephemeral=True
            )
            return
    
    ticket_type_names = {
        "report": "Segnalazione",
        "unwarn": "Richiesta-Unwarn",
        "unmute": "Richiesta-Unmute",
        "other": "Altro"
    }
    
    ticket_name = f"ticket-{ticket_type_names[type.value]}-{interaction.user.name}"
    
    overwrites = {
        interaction.guild.default_role: discord.PermissionOverwrite(read_messages=False),
        interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        interaction.guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
    }
    
    for role in interaction.guild.roles:
        if role.name in ["Helper", "Mod", "Head Mod", "Admin", "Major Admin", "Owner"]:
            overwrites[role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
    
    try:
        ticket_channel = await category.create_text_channel(
            name=ticket_name,
            overwrites=overwrites
        )
        
        ticket_embed = discord.Embed(
            title=f"🎫 Nuovo Ticket - {type.name}",
            color=discord.Color.blue(),
            description=f"**Aperto da:** {interaction.user.mention}\n"
                       f"**Tipo:** {type.name}\n"
                       f"**Descrizione:**\n{description}",
            timestamp=datetime.now()
        )
        ticket_embed.set_footer(text=f"Ticket ID: {ticket_channel.id}")
        
        await ticket_channel.send(
            f"{interaction.user.mention} - Ticket creato!\nUno staffer ti risponderà a breve.",
            embed=ticket_embed
        )
        
        await interaction.response.send_message(
            f"✅ Ticket creato con successo! {ticket_channel.mention}",
            ephemeral=True
        )
        
    except discord.Forbidden:
        await interaction.response.send_message(
            "❌ Non ho i permessi per creare canali!",
            ephemeral=True
        )
    except Exception as e:
        await interaction.response.send_message(
            f"❌ Errore durante la creazione del ticket: {str(e)}",
            ephemeral=True
        )


@bot.tree.command(name="closeticket", description="Chiude un ticket (solo staff)")
async def close_ticket_command(interaction: discord.Interaction):
    if not any(role.name in ["Helper", "Mod", "Head Mod", "Admin", "Major Admin", "Owner"] for role in interaction.user.roles):
        await interaction.response.send_message(
            "❌ Solo lo staff può chiudere ticket!",
            ephemeral=True
        )
        return
    
    if not interaction.channel.name.startswith("ticket-"):
        await interaction.response.send_message(
            "❌ Questo comando può essere usato solo nei canali ticket!",
            ephemeral=True
        )
        return
    
    await interaction.response.send_message(
        f"🔒 Ticket chiuso da {interaction.user.mention}. Il canale verrà eliminato tra 5 secondi..."
    )
    
    await asyncio.sleep(5)
    await interaction.channel.delete(reason=f"Ticket chiuso da {interaction.user.name}")


try:
    token = os.getenv("TOKEN") or ""
    if token == "":
        raise Exception("Please add your token to the Secrets pane.")
    bot.run(token)
except discord.HTTPException as e:
    if e.status == 429:
        print(
            "The Discord servers denied the connection for making too many requests"
        )
        print(
            "Get help from https://stackoverflow.com/questions/66724687/in-discord-py-how-to-solve-the-error-for-toomanyrequests"
        )
    else:
        raise e
