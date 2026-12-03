"""Built-in game names for Bluff (separated by | so names can contain commas)."""

_RAW = """
Minecraft|Fortnite|VALORANT|League of Legends|Counter-Strike 2|Apex Legends|Rocket League|ELDEN RING|Overwatch 2|Grand Theft Auto V
EA SPORTS FC 25|FIFA 23|Garry's Mod|Wordle|Roblox|Genshin Impact|Dota 2|Tom Clancy's Rainbow Six Siege|Call of Duty: Warzone|Call of Duty: Modern Warfare III
Call of Duty: Black Ops 6|Destiny 2|Team Fortress 2|Terraria|Stardew Valley|Among Us|Fall Guys|Rust|ARK: Survival Evolved|DayZ
PUBG: BATTLEGROUNDS|Lethal Company|Phasmophobia|Palworld|Helldivers 2|Baldur's Gate 3|Cyberpunk 2077|The Witcher 3: Wild Hunt|Red Dead Redemption 2|Hogwarts Legacy
Diablo IV|Path of Exile|Path of Exile 2|World of Warcraft|Final Fantasy XIV|Old School RuneScape|RuneScape 3|Lost Ark|New World|Guild Wars 2
Hearthstone|Marvel Rivals|Deadlock|Smite|Paladins|Brawlhalla|Warframe|Sea of Thieves|No Man's Sky|Elite Dangerous
Euro Truck Simulator 2|American Truck Simulator|Microsoft Flight Simulator|Forza Horizon 5|Forza Horizon 4|Gran Turismo 7|Assetto Corsa|iRacing|F1 24|Need for Speed Heat
The Sims 4|Cities: Skylines|Cities: Skylines II|Planet Zoo|Planet Coaster|Factorio|Satisfactory|RimWorld|Oxygen Not Included|Dyson Sphere Program
Valheim|Subnautica|Subnautica: Below Zero|The Forest|Sons of the Forest|7 Days to Die|Project Zomboid|Green Hell|Raft|Grounded
Hades|Hades II|Hollow Knight|Hollow Knight: Silksong|Celeste|Cuphead|Dead Cells|Slay the Spire|Vampire Survivors|Balatro
Undertale|Deltarune|Hotline Miami|Risk of Rain 2|Enter the Gungeon|The Binding of Isaac: Rebirth|Ori and the Will of the Wisps|Shovel Knight|Inscryption|Disco Elysium
Dark Souls III|Dark Souls: Remastered|Sekiro: Shadows Die Twice|Bloodborne|Lies of P|Black Myth: Wukong|Monster Hunter: World|Monster Hunter Rise|Monster Hunter Wilds|Nioh 2
God of War|God of War Ragnarok|Marvel's Spider-Man Remastered|Marvel's Spider-Man 2|Horizon Zero Dawn|Horizon Forbidden West|The Last of Us Part I|Ghost of Tsushima|Death Stranding|Control
Resident Evil 2|Resident Evil 4|Resident Evil Village|Silent Hill 2|Dead Space|Alan Wake 2|Outlast|Five Nights at Freddy's|Dead by Daylight|Content Warning
The Elder Scrolls V: Skyrim|The Elder Scrolls Online|Oblivion Remastered|Fallout 4|Fallout 76|Fallout: New Vegas|Starfield|Mass Effect Legendary Edition|Dragon Age: Inquisition|Dragon Age: The Veilguard
Assassin's Creed Valhalla|Assassin's Creed Odyssey|Assassin's Creed Mirage|Assassin's Creed Shadows|Far Cry 6|Far Cry 5|Watch Dogs 2|Tom Clancy's The Division 2|Ghost Recon Wildlands|For Honor
Battlefield 2042|Battlefield V|Battlefield 1|Battlefield 4|Star Wars Battlefront II|Star Wars Jedi: Survivor|Star Wars: The Old Republic|Star Wars Outlaws|Titanfall 2|Halo Infinite
Halo: The Master Chief Collection|Gears 5|Doom Eternal|DOOM (2016)|Quake Champions|Borderlands 3|Borderlands 2|Tiny Tina's Wonderlands|Left 4 Dead 2|Back 4 Blood
Portal 2|Half-Life 2|Half-Life: Alyx|Counter-Strike: Global Offensive|Counter-Strike: Source|Day of Defeat|Hunt: Showdown|Escape from Tarkov|Squad|Arma 3
Arma Reforger|Insurgency: Sandstorm|Ready or Not|Tom Clancy's Rainbow Six Extraction|Ghost Recon Breakpoint|Sniper Elite 5|Hell Let Loose|Post Scriptum|Mordhau|Chivalry 2
Deep Rock Galactic|Risk of Rain Returns|Remnant II|Remnant: From the Ashes|Warhammer 40,000: Darktide|Warhammer: Vermintide 2|Total War: Warhammer III|Total War: Three Kingdoms|Total War: Rome II|Age of Empires II: Definitive Edition
Age of Empires IV|Age of Mythology: Retold|StarCraft II|Warcraft III: Reforged|Sid Meier's Civilization VI|Sid Meier's Civilization VII|Crusader Kings III|Europa Universalis IV|Hearts of Iron IV|Stellaris
XCOM 2|Frostpunk|Frostpunk 2|Against the Storm|Manor Lords|Anno 1800|They Are Billions|Northgard|Kenshi|Mount & Blade II: Bannerlord
Overcooked! 2|It Takes Two|A Way Out|Unravel Two|Human: Fall Flat|Gang Beasts|Stumble Guys|Ultimate Chicken Horse|Pummel Party|The Jackbox Party Pack 9
Among Us VR|Goose Goose Duck|Town of Salem|Project Winter|Dread Hunger|Secret Neighbor|Phasmophobia VR|Gartic Phone|skribbl.io|Tabletop Simulator
Cult of the Lamb|Little Nightmares II|Inside|Limbo|Firewatch|What Remains of Edith Finch|Gone Home|The Stanley Parable|Superhot|Untitled Goose Game
Grand Theft Auto: San Andreas|Grand Theft Auto IV|Grand Theft Auto Online|Mafia: Definitive Edition|Saints Row|Sleeping Dogs|Just Cause 4|Watch Dogs|Crackdown 3|Payday 2
PAYDAY 3|Cyberpunk 2077: Phantom Liberty|Skull and Bones|Atlas|Conan Exiles|Enshrouded|Nightingale|Pacific Drive|V Rising|Dune: Awakening
Return to Moria|Abiotic Factor|Core Keeper|Don't Starve Together|Terraria: Calamity|Starbound|Stardew Valley Expanded|Graveyard Keeper|Littlewood|Coral Island
Slime Rancher 2|My Time at Portia|My Time at Sandrock|Disney Dreamlight Valley|Animal Crossing: New Horizons|Hello Kitty Island Adventure|Spiritfarer|A Short Hike|Unpacking|PowerWash Simulator
House Flipper|Car Mechanic Simulator|Farming Simulator 22|Farming Simulator 25|SnowRunner|MudRunner|Truck Simulator|Bus Simulator 21|Train Sim World 4|Ship Simulator
BeamNG.drive|Assetto Corsa Competizione|Automobilista 2|Project CARS 2|DiRT Rally 2.0|EA SPORTS WRC|Trackmania|Rocket Racing|Mario Kart 8 Deluxe|Crash Team Racing
Super Smash Bros. Ultimate|Super Mario Odyssey|The Legend of Zelda: Breath of the Wild|The Legend of Zelda: Tears of the Kingdom|Pokemon Scarlet|Pokemon Violet|Pokemon GO|Pokemon UNITE|Pokemon Legends: Arceus|Splatoon 3
Street Fighter 6|Tekken 8|Mortal Kombat 1|Guilty Gear -Strive-|Dragon Ball FighterZ|Dragon Ball: Sparking! ZERO|Granblue Fantasy: Versus|Super Smash Bros. Melee|Brawlhalla Arena|MultiVersus
Naraka: Bladepoint|Dead Island 2|Dying Light 2|Dying Light|Days Gone|State of Decay 2|The Walking Dead: Saints & Sinners|Zombie Army 4|World War Z|Killing Floor 2
NBA 2K25|NBA 2K24|Madden NFL 25|MLB The Show 24|NHL 24|eFootball|Football Manager 2024|Football Manager 2025|PGA Tour 2K23|WWE 2K24
Rocket League Sideswipe|Fall Guys Ultimate Knockout|Knockout City|Splitgate|Splitgate 2|XDefiant|THE FINALS|Spectre Divide|Concord|Supervive
Albion Online|Black Desert|Blue Protocol|Tower of Fantasy|Wuthering Waves|Honkai: Star Rail|Zenless Zone Zero|Honkai Impact 3rd|Punishing: Gray Raven|Arknights
Fire Emblem Heroes|Fate/Grand Order|Uma Musume Pretty Derby|Blue Archive|Girls' Frontline 2|NIKKE: Goddess of Victory|Epic Seven|RAID: Shadow Legends|Clash of Clans|Clash Royale
Brawl Stars|Candy Crush Saga|Subway Surfers|Temple Run 2|Mobile Legends: Bang Bang|Free Fire|Call of Duty: Mobile|PUBG Mobile|League of Legends: Wild Rift|Wild Rift Arena
Teamfight Tactics|Legends of Runeterra|Arena of Valor|Honor of Kings|Dota Underlords|Auto Chess|Magic: The Gathering Arena|Yu-Gi-Oh! Master Duel|Gwent|Shadowverse
Marvel Snap|Hearthstone Battlegrounds|Slay the Spire 2|Monster Train|Griftlands|Darkest Dungeon II|Darkest Dungeon|Divinity: Original Sin 2|Pathfinder: Wrath of the Righteous|Pillars of Eternity
Wasteland 3|Pathfinder: Kingmaker|Solasta|Tyranny|Torchlight II|Grim Dawn|Last Epoch|Titan Quest|Sacred 2|Chess.com
Lichess|Minesweeper|Solitaire|Tetris Effect|Tetris 99|Puyo Puyo Tetris|Bejeweled 3|Peggle 2|Plants vs. Zombies|Plants vs. Zombies: Garden Warfare 2
Bloons TD 6|Kingdom Rush|Crypt of the NecroDancer|Rhythm Doctor|Beat Saber|osu!|Rocksmith+|Guitar Hero Live|Just Dance 2024|Clone Hero
Friday Night Funkin'|Geometry Dash|Project Diva Mega Mix+|Hatsune Miku: Colorful Stage|Cytus II|Phigros|Arcaea|Lanota|Warhammer 40,000: Space Marine 2|S.T.A.L.K.E.R. 2: Heart of Chornobyl
Metro Exodus|Atomic Heart|Hell Is Us|Kingdom Come: Deliverance II|Mount & Blade: Warband|Wolfenstein II: The New Colossus|Prey|Hi-Fi Rush|Sifu|Returnal
Ratchet & Clank: Rift Apart|Stray|Tunic|Outer Wilds|Pizza Tower|Neon White|Call of Duty: Black Ops III|Call of Duty: Black Ops Cold War|Call of Duty: Modern Warfare II|Call of Duty: WWII
Call of Duty: Vanguard|Call of Duty: Black Ops II|Call of Duty 4: Modern Warfare|Medal of Honor: Above and Beyond|Wolfenstein: Youngblood|Realm Royale|Spellbreak|Crab Game|Pavlov VR|Gorilla Tag
VRChat|Rec Room|BONELAB|Half-Life 2: Episode Two|Grand Theft Auto VI
"""


def _build():
    seen, out = set(), []
    for chunk in _RAW.replace("\n", "|").split("|"):
        name = chunk.strip()
        if name and name.lower() not in seen:
            seen.add(name.lower())
            out.append(name)
    return out


GAMES = _build()
