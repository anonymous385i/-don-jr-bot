DON JR – STARTPAKET
==================

Enthaltene Funktionen
---------------------
- Online-Status und !ping
- !help mit Befehlsübersicht
- !serverinfo und !userinfo
- Moderation: !clear, !kick, !ban, !timeout
- Willkommensnachricht bei neuen Mitgliedern
- Server-Logs für Beitritte, Austritte und Moderationsaktionen
- Einrichtung der Kanäle per !setwelcome #kanal und !setlogs #kanal
- Konfiguration wird in config.json gespeichert

WICHTIG: SICHERHEIT
-------------------
- Trage deinen echten Bot-Token NICHT in main.py, .env.example oder in den Chat ein.
- Lege ihn in Replit unter Secrets/Environment Variables mit dem Namen
  DISCORD_TOKEN an.
- Falls der Token jemals öffentlich wurde: im Discord Developer Portal zurücksetzen.

START IN REPLIT (allgemein)
--------------------------
1. ZIP-Datei in Replit importieren.
2. Abhängigkeit aus requirements.txt installieren lassen.
3. In Secrets/Environment Variables den Schlüssel DISCORD_TOKEN und
   als Wert deinen Bot-Token eintragen.
4. In Discord Developer Portal unter Bot die Intents SERVER MEMBERS INTENT
   und MESSAGE CONTENT INTENT einschalten.
5. Bot starten.

DISCORD-BERECHTIGUNGEN
---------------------
Der Bot braucht nur die Berechtigungen, die seine Funktionen benötigen:
View Channels, Send Messages, Read Message History, Embed Links,
Manage Messages, Kick Members, Ban Members, Moderate Members.
Für Begrüßungen zusätzlich Server Members Intent.

HINWEIS ZUM UMFANG
-----------------
Dies ist die erste lauffähige Grundversion, kein fertiger Komplett-Bot.
Tickets, XP/Level, Giveaways, Anti-Raid/Anti-Spam, Voice-Funktionen,
individuelle Custom Commands und ein Web-Dashboard sind noch nicht
enthalten und können in weiteren Schritten ergänzt werden.
