import asyncio
import datetime
import json
import os
import pathlib
import platform
import shutil
import subprocess
import sys
from uuid import UUID
from datetime import datetime, timezone
from hurry.filesize import size

import httpx
import platformdirs as plat
import requests
from loguru import logger

import utilities.mcUtilities as mcUtilities
from utilities import db, tunneling, eventBuses
from utilities.eventBuses import EventBus
from utilities.miscellaneous import getSystem, getResourceRuntimePath

# TODO : Make download system better by having an entire custom manifest with download URL

logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:HH:mm:ss}</green> | "
           "<level>{level: <8}</level> | "
           "<cyan>{file.name}</cyan> | "
           "{message}",
    colorize=True
)

appDataDir = plat.PlatformDirs(appname="SelvData", appauthor=False)
appDataDirPath = appDataDir.user_data_path

appDir = plat.PlatformDirs(appname="Selv", appauthor=False)
appDirPath = appDir.user_data_path

serversDir = appDataDirPath / 'servers'
jarsDir = appDirPath / 'jars'
javaDir = appDirPath / 'JREs'

creationBus: EventBus = eventBuses.getCreationBus()

platformName = platform.system()
if platformName == "Windows":
    filename = "java.exe"
elif platformName == "Linux":
    filename = "java"
else:
    raise OSError("Unsupported OS")


async def broadcastProgress(step, total=None, progress=None, progressRaw=None):
    data = {
        "step": step,
        "status": "running",
    }

    # Only keeping elements that are provided
    for key, val in {"total": total, "progress": progress,"progressRaw": progressRaw}.items():
        if val:
            data[key] = val

    await creationBus.broadcast(data)


async def checkForJavaInstall(javaVersion, install=False):
    """
    Checks if java version has already been downloaded, else if install downloads it

    Returns : java file (java.exe or java) path
    """
    if platformName == "Windows":
        archivePath = javaDir / f'java{javaVersion}-archive.zip'
    elif platformName == "Linux":
        archivePath = javaDir / f'java{javaVersion}-archive.tar.gz'
    else:
        raise OSError("Unsupported OS")

    # Check if file has already been downloaded:
    javaFile = (javaDir / f"java{javaVersion}" / 'bin' / filename)

    # Si le dossier n'existe pas, le télécharger
    if not javaFile.exists() and install:
        logger.info("Le fichier java n'a pas encore été téléchargé, lancement du processus")

        javaDir.mkdir(parents=True, exist_ok=True)

        await downloadAndSendProgress(
            f'https://api.adoptium.net/v3/binary/latest/{javaVersion}/ga/{platformName.lower()}/'
            f'x64/jre/hotspot/normal/eclipse',
            archivePath,
            "javaDownload")

        logger.debug("Archive java téléchargée, début de l'extraction..")

        # Extraction des fichiers
        shutil.unpack_archive(archivePath,
                              (javaDir / f'java{javaVersion}'))
        # Supprimer l'archive
        os.remove(archivePath)
        logger.debug("Extraction du fichier java réalisée avec succès.")

        # Remonter les dossiers d'un niveau (on a java{javaVersion}/sousDossierJava/[contenu] pour le moment)
        javaVersionFile = javaDir / f'java{javaVersion}'
        dossierIntermediaire = javaVersionFile / (next(javaVersionFile.iterdir()))
        for item in dossierIntermediaire.iterdir():
            shutil.move(str(item), str(javaVersionFile))
        # Suppression du dossier intérmediaire
        dossierIntermediaire.rmdir()
    elif javaFile.exists() and install:
        await creationBus.broadcast({
            "step": "javaDownload",
            "status": "skipped"
        })
        logger.info("Le fichier java à déja été téléchargé, saut de l'étape de téléchargement.")


async def getJavaPath(mcVersion: str, install=False):
    """
    Returns the path of java for the specified minecraft version
    If install and the java version is not installed, it will be downloaded.
    """
    javaVersion: int = 0
    versionPrefix = int(mcVersion.split('.')[0])
    versionNum = int(mcVersion.split('.')[1])
    if versionPrefix == 1:
        if 8 <= versionNum <= 11:
            javaVersion = 8
        elif 12 <= versionNum <= 16:
            javaVersion = 11
        elif 17 <= versionNum <= 19:
            javaVersion = 17
        elif 20 <= versionNum:
            javaVersion = 21
        else:
            logger.error(f"Version du jeu {mcVersion} non reconnue..")
    else:
        # Versions plus récentes
        if versionPrefix >= 26:
            javaVersion = 25

    await checkForJavaInstall(javaVersion, install)
    return javaDir / f"java{javaVersion}" / 'bin' / filename


async def createStartBatFile(serverName, version, maxRam, serverFileName):
    javaPath = await getJavaPath(version)
    with open(serversDir / serverName / 'start.bat', "w") as file:
        file.write(f"@echo off \n\"{javaPath}\" -Xmx{maxRam}G -jar {serverFileName} nogui")


async def editAutoForgeBatFile(serverName, mcVersion, maxRam):
    serverPath = serversDir / serverName
    # Override les arguments de la JVM initiaux
    with open(serverPath / "user_jvm_args.txt", 'w') as argsFile:
        argsFile.write(f" -Xmx{maxRam}G")

    forgeVersion = await getForgeVersion(mcVersion)

    javaPath = await getJavaPath(mcVersion)

    # Override le start.bat pour le démarrer en noGUi est forcer l'utilisation du JRE portable installé
    with open(serverPath / "run.bat", 'w') as batFile:
        batFile.write(f"@echo off\n"
                      f"\"{javaPath}\" @user_jvm_args.txt @libraries/net/minecraftforge/forge/{mcVersion}-{forgeVersion}/"
                      f"win_args.txt %*\n")


def getFrpcBinaryPath():
    system = getSystem()

    if system == "Windows":
        return getResourceRuntimePath("binaries/frpc/frpc.exe")
    elif system == "Linux":
        return getResourceRuntimePath("binaries/frpc/frpc")
    else:
        raise RuntimeError(f"OS non supporté: {system}")


def createFrpcFolder(server: mcUtilities.Server):
    # TODO : Maybe centralize frpc toml
    backendRoot = pathlib.Path(__file__).resolve().parent.parent
    folderPath = pathlib.Path(server.path) / ".selv"
    frpcFolderPath = folderPath / "frpc"
    mdFilePath = folderPath / "README.md"

    # Create folders
    if not folderPath.exists():
        frpcFolderPath.mkdir(parents=True, exist_ok=True)
        mdFilePath.touch(exist_ok=True)

    # Fill md file
    mdTemplatePath = getResourceRuntimePath("templates/frpc-markdown-template.md")
    mdContent = mdTemplatePath.read_text(encoding="utf-8")

    with open(mdFilePath, "w", encoding="utf-8") as file:
        file.write(mdContent)


async def downloadAndSendProgress(url, dest, stepName):
    currentProgress: int = 0
    async with httpx.AsyncClient(follow_redirects=True, timeout=30.0) as client:
        async with client.stream("GET", url) as response:
            try:
                response.raise_for_status()
                length = response.headers.get("Content-Length")
                fileSize = int(length) if length else None
                with open(dest, "wb") as file:
                    async for chunk in response.aiter_bytes():
                        if not fileSize:
                            # If the server did not send the file size
                            await broadcastProgress(stepName, None, None, size(response.num_bytes_downloaded))
                        else:
                            currentProgressApprox = int(response.num_bytes_downloaded / fileSize * 100)
                            if currentProgressApprox > currentProgress:
                                # Only going up percent per percent
                                currentProgress = currentProgressApprox
                                await broadcastProgress(stepName, size(fileSize), currentProgress,
                                                        size(response.num_bytes_downloaded))
                        file.write(chunk)
            except httpx.HTTPStatusError:
                await creationBus.broadcast({
                    "step": stepName,
                    "status": "error"
                })
                raise Exception("Impossible de trouver le fichier à télécharger")
    await creationBus.broadcast({
        "step": stepName,
        "status": "finished"
    })


async def handleSpigotDownload(version: str):
    # Construire le lien de téléchargement
    spigotServerJarLink = f"https://getbukkit.org/spigot/spigot-{version}.jar"

    (jarsDir / "spigot").mkdir(parents=True, exist_ok=True)

    # Télécharger le jar
    await downloadAndSendProgress(spigotServerJarLink, jarsDir / f"spigot/Spigot-{version}.jar", "jarDownload")


async def handleSpigotCreation(name: str, uuid: UUID, type_: str, version: str, ram: int, owner: str):
    # Vérification : Si le fichier n'est pas déja téléchargé, l'installer.
    serverFile = jarsDir / 'spigot' / f"Spigot-{version}.jar"
    if not serverFile.exists():
        logger.info(f"Aucun serveur spigot {version} n'est téléchargé. Lancement du téléchargement..")
        await handleSpigotDownload(version)
    logger.debug("Copie du fichier vanilla vers le serveur.")
    # Créer le dossier du serveur
    (serversDir / name).mkdir(parents=True, exist_ok=True)
    # Déplacer le jar serveur dans le dossier du serveur
    shutil.copy(jarsDir / 'spigot' / f'Spigot-{version}.jar', serversDir / name / f'SpigotServer-{version}.jar')

    # Récuperer la date
    creationDate: str = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # Créer le fichier start.bat de lancement du serveur
    await createStartBatFile(name, version, ram, f'SpigotServer-{version}.jar')

    availablePort = await tunneling.getAvailableLocalPort()

    logger.debug("Création du serveur")
    # Créer le serveur
    server = mcUtilities.Server(name, creationDate, creationDate, ram, version, type_, str(serversDir / name), uuid,
                                None, availablePort, owner)
    server.init()
    logger.debug(f"Objet Server de {name} créé et sauvegardé.")

    return server


async def handleVanillaDownload(version: str) -> None:
    """
    Gère le téléchargement d'une version de paper.
    """
    await creationBus.broadcast({
        "step": "urlsFetching",
        "status": "running"
    })
    versionsManifestRoute = f"https://launchermeta.mojang.com/mc/game/version_manifest.json"
    # Récuperer le manifest paper de la version
    mojangVersionManifestRequest = requests.get(versionsManifestRoute)
    if mojangVersionManifestRequest.status_code != 200:
        logger.error(
            f"Erreur lors de la récuperation du manifest de mojang : {mojangVersionManifestRequest.status_code}")
        await creationBus.broadcast({
            "step": "urlsFetching",
            "status": "error"
        })
        return
    mojangVersionManifest = mojangVersionManifestRequest.json()
    # Boucler sur les versions
    for currentVersion in mojangVersionManifest["versions"]:
        # Si la version correspond
        if currentVersion['id'] == version:
            # Récuperer le lien vers les données de la version
            thisVersionManifestRoute = currentVersion["url"]
            break
    else:
        # Si le fichier n'est pas trouvé
        logger.error(f"Impossible de trouver la version {version} le manifest des versions mojang..")
        await creationBus.broadcast({
            "step": "urlsFetching",
            "status": "error"
        })
        return

    # Téléchargement du manifest de version
    thisVersionManifestRequest = requests.get(thisVersionManifestRoute)
    if thisVersionManifestRequest.status_code != 200:
        logger.error(f"Erreur lors du téléchargement du manifest de la version {version}:"
                     f" {thisVersionManifestRequest.status_code}")
        await creationBus.broadcast({
            "step": "urlsFetching",
            "status": "error"
        })
        return

    # Récuperation dans le manifest de version de l'url de téléchargement du fichier server
    serverJarUrl = thisVersionManifestRequest.json()['downloads']['server']['url']

    await creationBus.broadcast({
        "step": "urlsFetching",
        "status": "finished"
    })

    (jarsDir / "vanilla").mkdir(parents=True, exist_ok=True)

    # Télécharger le jar
    await downloadAndSendProgress(serverJarUrl, jarsDir / f"vanilla/Vanilla-{version}.jar", "jarDownload")


async def handleVanillaCreation(name: str, uuid: UUID, type_: str, version: str, ram: int, owner: str):
    # Vérification : Si le fichier n'est pas déja téléchargé, l'installer.
    serverFile = jarsDir / 'vanilla' / f"Vanilla-{version}.jar"
    if not serverFile.exists():
        logger.info(f"Aucun serveur vanilla {version} n'est téléchargé. Lancement du téléchargement..")
        await handleVanillaDownload(version)
    logger.debug("Copie du fichier vanilla vers le serveur.")
    # Créer le dossier du serveur
    (serversDir / name).mkdir(parents=True, exist_ok=True)
    # Déplacer le jar serveur dans le dossier du serveur
    shutil.copy(jarsDir / 'vanilla' / f'Vanilla-{version}.jar', serversDir / name / f'VanillaServer-{version}.jar')

    # Récuperer la date
    creationDate: str = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # Créer le fichier start.bat de lancement du serveur
    await createStartBatFile(name, version, ram, f'VanillaServer-{version}.jar')

    availablePort = await tunneling.getAvailableLocalPort()

    logger.debug("Création du serveur")
    # Créer le serveur
    server = mcUtilities.Server(name, creationDate, creationDate, ram, version, type_, str(serversDir / name), uuid,
                                None, availablePort, owner)
    server.init()
    logger.debug(f"Objet Server de {name} créé et sauvegardé.")

    return server


async def handlePaperDownload(version: str) -> None:
    """
    Gère le téléchargement d'une version de paper.
    """
    await creationBus.broadcast({
        "step": "urlsFetching",
        "status": "running"
    })
    # Déterminer la route api qui sera utilisée :
    apiRoute = f"https://fill.papermc.io/v3/projects/paper/versions/{version}/builds"
    # Récuperer le manifest paper de la version
    paperVersionManifestRequest = requests.get(apiRoute)
    if paperVersionManifestRequest.status_code != 200:
        logger.error(f"Erreur lors de la récuperation du manifest de paper : {paperVersionManifestRequest.status_code}")
        await creationBus.broadcast({
            "step": "urlsFetching",
            "status": "error"
        })
        return

    paperVersionManifest = paperVersionManifestRequest.json()
    # Récuperer le lien de téléchargement
    jarFileLink = paperVersionManifest[0]['downloads']["server:default"]["url"]

    await creationBus.broadcast({
        "step": "urlsFetching",
        "status": "finished"
    })

    # Télécharger le jar
    (jarsDir / "paper").mkdir(parents=True, exist_ok=True)

    await downloadAndSendProgress(jarFileLink, jarsDir / f"paper/Paper-{version}.jar", "jarDownload")


async def handlePaperCreation(name: str, uuid: UUID, type_: str, version: str, ram: int, owner: str):
    # Shield qui empeche le téléchargement de versions non prises en charge
    if int(version.split('.')[0]) == 1 and int(version.split('.')[1]) < 12:
        logger.error("Seul les versions supérieur a la 1.12 sont stable et suportées par paper.")
        return
    # Vérification : Si le fichier n'est pas déja téléchargé, l'installer.
    serverFile = jarsDir / 'paper' / f"Paper-{version}.jar"
    if not serverFile.exists():
        logger.info(f"Aucun serveur paper {version} n'est téléchargé. Lancement du téléchargement..")
        await handlePaperDownload(version)
    logger.debug("Copie du fichier paper vers le serveur.")
    # Créer le dossier du serveur
    (serversDir / name).mkdir(parents=True, exist_ok=True)
    # Déplacer le jar serveur dans le dossier du serveur
    shutil.copy(jarsDir / 'paper' / f'Paper-{version}.jar', serversDir / name / f'PaperServer-{version}.jar')

    # Récuperer la date
    creationDate: str = datetime.now(timezone.utc).isoformat(timespec="seconds")

    logger.info(f"{creationDate = }")

    # Créer le fichier start.bat de lancement du serveur
    await createStartBatFile(name, version, ram, f'PaperServer-{version}.jar')

    availablePort = await tunneling.getAvailableLocalPort()

    logger.debug("Création du serveur")
    # Créer le serveur
    server = mcUtilities.Server(name, creationDate, creationDate, ram, version, type_, str(serversDir / name), uuid,
                                None, availablePort, owner)
    server.init()
    logger.debug(f"Objet Server de {name} créé et sauvegardé.")

    return server


async def getForgeVersion(version):
    # Déterminer la route api qui sera utilisée :
    forgeManifestRoute = f"https://files.minecraftforge.net/net/minecraftforge/forge/promotions_slim.json"
    # Récuperer le manifest paper de la version
    forgeManifestRequest = requests.get(forgeManifestRoute)
    if forgeManifestRequest.status_code != 200:
        logger.error(f"Erreur lors de la récuperation du manifest de forge : {forgeManifestRequest.status_code}")
        await creationBus.broadcast({
            "step": "urlsFetching",
            "status": "error"
        })
        return
    forgeManifest = forgeManifestRequest.json()
    # Récuperer les données de versions
    forgeVersions = forgeManifest['promos']
    # Regarder si une version recommandée existe pour cette version :
    if f'{version}-recommended' in forgeVersions:
        # Si une version recommandée existe, la prendre
        return forgeVersions[f'{version}-recommended']
    elif f'{version}-latest' in forgeVersions:
        # Fallback sur la latest
        return forgeVersions[f'{version}-latest']
    else:
        logger.error(f"Err forgeNoSupport: Forge ne supporte pas la version {version}, adapter les fichiers de config "
                     f"front")
        await creationBus.broadcast({
            "step": "urlsFetching",
            "status": "error"
        })
        return None


async def handleForgeDownload(version: str):
    """
       Gère le téléchargement d'une version de forge.
    """
    await creationBus.broadcast({
        "step": "urlsFetching",
        "status": "running"
    })
    forgeVersion = await getForgeVersion(version)
    # Forger l'url du jar
    jarFileLink = (f"https://maven.minecraftforge.net/net/minecraftforge/forge/{version}-{forgeVersion}/"
                   f"forge-{version}-{forgeVersion}-installer.jar")

    await creationBus.broadcast({
        "step": "urlsFetching",
        "status": "finished"
    })

    # Télécharger le jar
    (jarsDir / "forge").mkdir(parents=True, exist_ok=True)
    await downloadAndSendProgress(jarFileLink, jarsDir / f"forge/ForgeInstaller-{version}.jar", "jarDownload")


async def handleForgeCreation(name: str, uuid: UUID, type_: str, version: str, ram: int, owner: str):
    # Vérification : Si le fichier n'est pas déja téléchargé, l'installer.
    serverFile = jarsDir / 'forge' / f"ForgeInstaller-{version}.jar"
    if not serverFile.exists():
        logger.info(f"Aucun serveur forge {version} n'est téléchargé. Lancement du téléchargement..")
        await handleForgeDownload(version)
    logger.debug("Copie du fichier installeur forge vers le serveur.")
    # Créer le dossier du serveur
    (serversDir / name).mkdir(parents=True, exist_ok=True)
    # Déplacer le jar serveur dans le dossier du serveur
    shutil.copy(jarsDir / 'forge' / f'ForgeInstaller-{version}.jar', serversDir / name / f'ForgeInstaller.jar')

    await creationBus.broadcast({
        "step": "forgeInstall",
        "status": "running"
    })

    # Executer l'installeur nouvellement créé
    process = await asyncio.create_subprocess_exec(
        str(await getJavaPath(version)),
        "-jar",
        "ForgeInstaller.jar",
        "--installServer",
        cwd=serversDir / name,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    _, stderr = await process.communicate()

    if process.returncode != 0:
        await creationBus.broadcast({
            "step": "forgeInstall",
            "status": "error"
        })
        raise RuntimeError(f"Erreur lors de l'installation de Forge : {stderr.decode()}")

    await creationBus.broadcast({
        "step": "forgeInstall",
        "status": "finished"
    })

    os.remove(serversDir / name / "ForgeInstaller.jar")

    # Si la version de forge est supérieur ou égale à 1.17, un bat sera généré automatiquement
    if int(version.split('.')[0]) == 1 and int(version.split('.')[1]) < 17:
        # Créer le fichier start.bat de lancement du serveur
        await createStartBatFile(name, version, ram, f'minecraft_server.{version}.jar')
    else:
        # Il est cependant nécessaire de modifier le fichier bat généré
        await editAutoForgeBatFile(name, version, ram)

    # Récuperer la date
    creationDate: str = datetime.now(timezone.utc).isoformat(timespec="seconds")

    availablePort = await tunneling.getAvailableLocalPort()

    logger.debug("Création du serveur")
    # Créer le serveur
    server = mcUtilities.Server(name, creationDate, creationDate, ram, version, type_, str(serversDir / name), uuid,
                                None, availablePort, owner)
    server.init()
    logger.debug(f"Objet Server de {name} créé et sauvegardé.")

    return server


async def createServer(name: str, uuid: UUID, type_: str, version: str, ram: int, owner: str):
    # Reset creation eventbus val
    creationBus.setValue(0)
    # Force installation of java in the first place if it isn't already.
    _ = await getJavaPath(version, install=True)
    match type_:
        case "vanilla":
            server = await handleVanillaCreation(name, uuid, type_, version, ram, owner)
        case "spigot":
            server = await handleSpigotCreation(name, uuid, type_, version, ram, owner)
        case "paper":
            server = await handlePaperCreation(name, uuid, type_, version, ram, owner)
        case "forge":
            server = await handleForgeCreation(name, uuid, type_, version, ram, owner)
        case _:
            logger.error(f"Le type du serveur n'a pas été reconnu. Type : {type_}")
            return
    createFrpcFolder(server)

    # Reset creation eventbus val
    creationBus.setValue(0)


def getServerRam(name, path):
    batFile = pathlib.Path(mcUtilities.findSpecifiedFileByExtension("bat", path))
    if not batFile.exists():
        logger.warning(f"No bat file seems to exist for {name}")
    batFileContent = batFile.read_text().split(r"\n")
    startCommandArgs = batFileContent[1].split(" ")
    for arg in startCommandArgs:
        if arg.startswith("-Xmx"):
            return arg[4:]
    else:
        logger.error("No max ram is indicated. One must be provided.")
        return "askUser"


async def importServer(name: str, path: str | pathlib.Path, ram, version, serverType, uuid, owner):
    # TODO: Create a system that automatically gets servers datas
    # Récuperer la date
    creationDate: str = datetime.now(timezone.utc).isoformat(timespec="seconds")

    availablePort = await tunneling.getAvailableLocalPort()

    logger.debug("Import du serveur")
    # Créer le serveur
    server = mcUtilities.Server(name=name, creationDate=creationDate, lastUseDate=creationDate, maxRam=ram,
                                version=version, serverType=serverType, path=path, uuid=uuid, owner=owner,
                                localPort=availablePort)
    server.init()
    logger.debug(f"Objet Server de {name} créé et sauvegardé.")
