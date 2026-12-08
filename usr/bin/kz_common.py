# #############################################################################
# SPDX-FileComment: Common module for kz Python scripts
#
# SPDX-FileCopyrightText: Karel Zimmer <info@karelzimmer.nl>
# SPDX-License-Identifier: CC0-1.0
# #############################################################################


# #############################################################################
# Imports
# #############################################################################

from systemd import journal  # type: ignore
import gettext
import os
import subprocess
import sys
import time

gettext.bindtextdomain('kz', '/usr/share/locale')
gettext.textdomain('kz')
_ = gettext.gettext


# #############################################################################
# Constants
# #############################################################################

# List NORMAL last here so that debugging doesn't bork the display.
BLUE: str = '\033[1;34m'
GREEN: str = '\033[1;32m'
RED: str = '\033[1;31m'
NORMAL: str = '\033[0m'


# #############################################################################
# Functions
# #############################################################################

def check_debian_package_manager(PROGRAM_NAME: str) -> int:
    """
    This function checks if a Debian package manager is already running and
    waits for the next check if so.
    """
    check_debian_package_manager: list[str] = ['pkexec',
                                               '/usr/bin/kz_common-pkexec']
    check_rhel: list[str] = ['grep', '--quiet', '--regexp=fedora|rhel',
                             '--extended-regexp', '/etc/os-release']
    sleep: int = 5
    text: str = f'Wait {sleep}s for another package manager to finish...'

    if subprocess.run(check_rhel,
                      stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL).returncode == 0:
        return 0

    while True:
        try:
            subprocess.run(check_debian_package_manager, check=True)
        except Exception:
            break
        else:
            logmsg(PROGRAM_NAME, 'info', text)
            time.sleep(sleep)

    return 0


def errmsg(PROGRAM_NAME: str, PROGRAM_DESC: str, UI_MODE: str,
           TEXT: str) -> None:
    """
    This function returns an error message.
    """
    logmsg(PROGRAM_NAME, 'error', TEXT)
    if UI_MODE == 'gui':
        errmsg_gui(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, TEXT)
    elif UI_MODE == 'tui':
        errmsg_tui(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, TEXT)
    else:
        errmsg_cli(TEXT)


def errmsg_gui(PROGRAM_NAME: str, PROGRAM_DESC: str, UI_MODE: str,
               TEXT: str) -> None:
    """
    This function returns an error message in the GUI.
    """
    text: str = ''
    zenity: list[str] = ['zenity',
                         '--error',
                         '--no-markup',
                         '--width', '600',
                         '--height', '100',
                         '--title', PROGRAM_DESC,
                         '--text', TEXT]

    try:
        subprocess.run(zenity, stderr=subprocess.DEVNULL)
    except KeyboardInterrupt:
        text = _('Program {} has been interrupted.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, text)
        term(PROGRAM_NAME, 130)
    except Exception as exc:
        text = str(exc)
        logmsg(PROGRAM_NAME, 'error', text)
        text = _('Program {} encountered an error.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, text)
        term(PROGRAM_NAME, 1)


def errmsg_tui(PROGRAM_NAME: str, PROGRAM_DESC: str, UI_MODE: str,
               TEXT: str) -> None:
    """
    This function returns an error message using a TUI.
    """
    dialog: list[str] = ['dialog',
                         '--mouse',
                         '--colors',
                         '--backtitle', PROGRAM_NAME,
                         '--title', PROGRAM_DESC,
                         '--msgbox', f'\\Zb\\Z1{TEXT}\\Zn',
                         '0', '0']
    text: str = ''

    try:
        subprocess.run(dialog, stderr=subprocess.DEVNULL)
    except KeyboardInterrupt:
        text = _('Program {} has been interrupted.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, text)
        term(PROGRAM_NAME, 130)
    except Exception as exc:
        text = str(exc)
        logmsg(PROGRAM_NAME, 'error', text)
        text = _('Program {} encountered an error.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, text)
        term(PROGRAM_NAME, 1)


def errmsg_cli(TEXT: str) -> None:
    """
    This function returns an error message via the CLI.
    """
    print(f'{RED}{TEXT}{NORMAL}', file=sys.stderr)


def infomsg(PROGRAM_NAME: str, PROGRAM_DESC: str, UI_MODE: str,
            TEXT: str) -> None:
    """
    This function returns an informational message.
    """
    logmsg(PROGRAM_NAME, 'info', TEXT)
    if UI_MODE == 'gui':
        infomsg_gui(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, TEXT)
    elif UI_MODE == 'tui':
        infomsg_tui(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, TEXT)
    else:
        infomsg_cli(TEXT)


def infomsg_gui(PROGRAM_NAME: str, PROGRAM_DESC: str, UI_MODE: str,
                TEXT: str) -> None:
    """
    This function returns an informational message in the GUI.
    """
    text: str = ''
    zenity: list[str] = ['zenity',
                         '--info',
                         '--no-markup',
                         '--width', '600',
                         '--height', '100',
                         '--title', PROGRAM_DESC,
                         '--text', TEXT]

    try:
        subprocess.run(zenity, stderr=subprocess.DEVNULL)
    except KeyboardInterrupt:
        text = _('Program {} has been interrupted.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, text)
        term(PROGRAM_NAME, 130)
    except Exception as exc:
        text = str(exc)
        logmsg(PROGRAM_NAME, 'error', text)
        text = _('Program {} encountered an error.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, text)
        term(PROGRAM_NAME, 1)


def infomsg_tui(PROGRAM_NAME: str, PROGRAM_DESC: str, UI_MODE: str,
                TEXT: str) -> None:
    """
    This function returns an informational message using a TUI.
    """
    dialog: list[str] = ['dialog',
                         '--mouse',
                         '--colors',
                         '--backtitle', PROGRAM_NAME,
                         '--title', PROGRAM_DESC,
                         '--msgbox', TEXT,
                         '0', '0']
    text: str = ''

    try:
        subprocess.run(dialog, stderr=subprocess.DEVNULL)
    except KeyboardInterrupt:
        text = _('Program {} has been interrupted.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, text)
        term(PROGRAM_NAME, 130)
    except Exception as exc:
        text = str(exc)
        logmsg(PROGRAM_NAME, 'error', text)
        text = _('Program {} encountered an error.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, text)
        term(PROGRAM_NAME, 1)
        text = _('Program {} encountered an error.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, UI_MODE, text)
        term(PROGRAM_NAME, 1)


def infomsg_cli(TEXT: str) -> None:
    """
    This function returns an informational message via the CLI.
    """
    print(f'{TEXT}', file=sys.stderr)


def init(PROGRAM_NAME: str) -> None:
    """
    This function performs initial actions.
    """
    bold: str = '\033[1m'
    text: str = ''

    # Check if systemd is available.
    if subprocess.run('type systemctl', shell=True,
                      stdout=subprocess.DEVNULL).returncode != 0:
        text = _('fatal: no systemd available')
        print(f'{RED}{text}{NORMAL}', file=sys.stderr)
        sys.exit(1)

    # Check if os release is available.
    if not os.path.exists('/etc/os-release'):
        text = _('fatal: no os release available')
        print(f'{RED}{text}{NORMAL}', file=sys.stderr)
        sys.exit(1)

    text = f'{bold}START logging for script {PROGRAM_NAME}{NORMAL}'
    logmsg(PROGRAM_NAME, 'start', text)
    text = f"Started ({' '.join(sys.argv)} as {os.getlogin()})."
    logmsg(PROGRAM_NAME, 'info', text)


def logmsg(PROGRAM_NAME: str, PRIORITY: str, TEXT: str) -> None:
    """
    This function records a message to the log.
    """
    message: str = ''
    priority: str = ''

    # If the log message contains unexpected characters such as line breaks,
    # the parser may consider the log line corrupt and *silently* ignore it.
    # Hence, replace all Line Feeds (\n) with [LF], all Carriage Returns (\r)
    # with [CR], and all Tabs (\t) with [TAB].
    message = TEXT.replace('\n', '[LF]').replace('\r', '[CR]')
    message = message.replace('\t', '[TAB]')

    priority = PRIORITY.upper()
    if priority == 'ERROR':
        message = f'*** [ERROR] {message} ***'
        journal.sendv(f'MESSAGE={message}', f'PRIORITY={journal.LOG_ERR}',
                      f'SYSLOG_IDENTIFIER={PROGRAM_NAME}')
    elif priority in ('START', 'STOP'):
        message = f'*** [{priority}] {message} ***'
        journal.sendv(f'MESSAGE={message}', f'PRIORITY={journal.LOG_NOTICE}',
                      f'SYSLOG_IDENTIFIER={PROGRAM_NAME}')
    else:
        message = f'[{priority}] {message}'
        journal.sendv(f'MESSAGE={message}', f'PRIORITY={journal.LOG_INFO}',
                      f'SYSLOG_IDENTIFIER={PROGRAM_NAME}')


def process_option_help(PROGRAM_NAME: str, PROGRAM_DESC: str,
                        HELP: str) -> None:
    """
    This function shows the available help.
    """
    program_name: str = PROGRAM_NAME.replace('kz-', 'kz ')
    text: str = ''

    text = f'{HELP}\n\n'
    text += _("Type 'man {}' for more information.").format(program_name)
    infomsg(PROGRAM_NAME, PROGRAM_DESC, 'cli', text)
    term(PROGRAM_NAME, 0)


def process_option_usage(PROGRAM_NAME: str, PROGRAM_DESC: str,
                         USAGE: str) -> None:
    """
    This function shows the available options.
    """
    program_name: str = PROGRAM_NAME.replace('kz-', 'kz ')
    text: str = ''

    text = f'{USAGE}\n\n'
    text += _("Type '{} --help' for more information.").format(program_name)
    infomsg(PROGRAM_NAME, PROGRAM_DESC, 'cli', text)
    term(PROGRAM_NAME, 0)


def process_option_version(PROGRAM_NAME: str, PROGRAM_DESC: str) -> None:
    """
    This function displays version, author, and license information.
    """
    build_id: str = 'n/a'  # ISO 8601 YYYY-MM-DDTHH:MM:SS
    fnf: BaseException
    exc: BaseException
    text: str = ''

    try:
        with open('/usr/share/doc/kz/build.id') as fh:
            build_id = f'{fh.read()}'
    except FileNotFoundError as fnf:
        text = str(fnf)
        logmsg(PROGRAM_NAME, 'error', text)
    except Exception as exc:
        text = str(exc)
        logmsg(PROGRAM_NAME, 'error', text)
        text = _('Program {} encountered an error.').format(PROGRAM_NAME)
        errmsg(PROGRAM_NAME, PROGRAM_DESC, 'cli', text)
        term(PROGRAM_NAME, 1)
    finally:
        text = f"{_('kz version 4.2.1 (built {}).').format(build_id)}\n\n"
        text += f"{_('Written by Karel Zimmer <info@karelzimmer.nl>.')}\n"
        text += _('License CC0 1.0 ' +
                  '<https://creativecommons.org/publicdomain/zero/1.0>.')
        infomsg(PROGRAM_NAME, PROGRAM_DESC, 'cli', text)
    term(PROGRAM_NAME, 0)


def term(PROGRAM_NAME: str, rc: int, UI_MODE: str = 'cli') -> None:
    """
    This function controls the termination.
    """
    bold: str = '\033[1m'
    status: str = '1/FAILURE'
    text: str = ''

    if UI_MODE == 'tui':
        subprocess.run(['reset'])
        subprocess.run(['clear', '-x'])

    if rc == 0:
        status = '0/SUCCESS'

    text = f'Ended (code=exited, status={status}).'
    logmsg(PROGRAM_NAME, 'info', text)
    text = f'Logging for script {PROGRAM_NAME}'
    logmsg(PROGRAM_NAME, 'stop', text)

    if rc == 0:
        sys.exit(0)
    else:
        sys.exit(1)
