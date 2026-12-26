#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Name:     7zip.py
# Purpose:  Wrapper module to list and extract ISO files using 7zip
# Authors:  Sundar
# Licence:  This file is a part of multibootusb package. You can redistribute it or modify
# under the terms of GNU General Public License, v.2 or above

import os
import platform
import subprocess
from . import config
from . import gen

if platform.system() == 'Windows':
    _7zip = gen.quote(gen.resource_path(os.path.join('data', 'tools', '7zip', '7z.exe')))
else:
    _7zip = '7z'


def extract_iso(src, dst, pattern=None, suppress_out=True):
    """
    Simple wrapper function to extract ISO file to destination
    :param src: Path to ISO file
    :param dst: Path to directory where the files are to be extracted
    :param pattern: The pattern to match the files to be extracted
    :param suppress_out: Kept for backwards compatibility; 7z output is captured.
    :return: True when 7z extracted the files, False if the ISO file was not found
    :raises RuntimeError: if 7z exits with a non-zero status
    """
    # 7z x -y -oC:\path_to_directory X:\path_to_iso_file.iso
    # 7z e archive.zip -oC:\path_to_directory *.cfg *.bin -r
    iso_path = src
    if platform.system() == 'Windows':
        cli_option = ' -ssc- -bb1'  # Linux does not accept this option (may be due to version diff).
    else:
        cli_option = ' -ssc- '

    if not os.path.exists(src):
        gen.log('ISO file could not be found on the location specified.')
        return False
    if not os.path.exists(dst):
        os.makedirs(dst, exist_ok=True)

    src = gen.quote(src)
    dst = gen.quote(dst)
    if pattern is None:
        _cmd = _7zip + cli_option + ' x -y -o' + dst + ' ' + src
    else:
        if type(pattern) is str:
            pattern = [pattern]
        pattern_str = ' '.join(gen.quote(s) for s in pattern)
        _cmd = _7zip + cli_option + ' x -y ' + src + \
               ' -o' + dst + ' ' + pattern_str + ' -r'
    gen.log('Executing ==> ' + _cmd)

    config.status_text = 'Status: Extracting ' + os.path.basename(src).strip()
    try:
        subprocess.check_output(_cmd, stderr=subprocess.PIPE,
                                stdin=subprocess.DEVNULL, shell=True)
    except subprocess.CalledProcessError as exc:
        message = describe_extract_failure(
            iso_path, exc.returncode,
            _decode_output(getattr(exc, 'stderr', b'')),
            _decode_output(getattr(exc, 'output', b'')))
        gen.log(message)
        raise RuntimeError(message) from exc
    return True


def _decode_output(data):
    """Decode captured subprocess output (bytes or str) without raising."""
    if data is None:
        return ''
    if isinstance(data, bytes):
        return data.decode('utf-8', 'ignore')
    return str(data)


def describe_extract_failure(iso_link, returncode, stderr_text='', stdout_text=''):
    """
    Build an actionable error message for a failed `7z x` run.

    :param iso_link: Path to the ISO file that was passed to 7z
    :param returncode: Exit status reported for the 7z command
    :param stderr_text: Captured stderr output (may be empty)
    :param stdout_text: Captured stdout output (may be empty)
    :return: Human readable message naming the ISO file, the exit status and
             the most relevant 7z diagnostic line
    """
    iso_name = os.path.basename(str(iso_link).replace('\\', '/')) or str(iso_link)
    if returncode == 127:
        return ("The 7-Zip (7z) command was not found while extracting the ISO '%s' "
                "(exit status 127). Install p7zip-full (Linux) or p7zip so that "
                "the 7z command is available, then try again." % iso_name)

    detail = ''
    for line in reversed((stderr_text or '').splitlines()):
        if line.strip():
            detail = line.strip()
            break
    if not detail:
        for line in (stdout_text or '').splitlines():
            low = line.lower()
            if 'error' in low or 'can not' in low or 'cannot' in low:
                detail = line.strip()
                break

    message = ("7-Zip could not extract the ISO '%s' (7z exit status %s). "
               "The ISO may be corrupt or incomplete, or the USB disk may be "
               "full or read-only. Verify the ISO checksum or download it again, "
               "free space on the USB disk, and upgrade p7zip (p7zip-full)."
               % (iso_name, returncode))
    if detail:
        message += ' 7-Zip said: %s' % detail
    return message


def describe_list_failure(iso_link, returncode, stderr_text='', stdout_text=''):
    """
    Build an actionable error message for a failed `7z l` run.

    :param iso_link: Path to the ISO file that was passed to 7z
    :param returncode: Exit status reported for the 7z command
    :param stderr_text: Captured stderr output (may be empty)
    :param stdout_text: Captured stdout output (may be empty)
    :return: Human readable message naming the ISO file, the exit status and
             the most relevant 7z diagnostic line
    """
    iso_name = os.path.basename(str(iso_link).replace('\\', '/')) or str(iso_link)
    if returncode == 127:
        return ("The 7-Zip (7z) command was not found while reading the ISO '%s' "
                "(exit status 127). Install p7zip-full (Linux) or p7zip so that "
                "the 7z command is available, then try again." % iso_name)

    detail = ''
    for line in reversed((stderr_text or '').splitlines()):
        if line.strip():
            detail = line.strip()
            break
    if not detail:
        for line in (stdout_text or '').splitlines():
            low = line.lower()
            if 'error' in low or 'can not' in low or 'cannot' in low:
                detail = line.strip()
                break

    message = ("7-Zip could not list the ISO '%s' (7z exit status %s). "
               "The ISO download may be corrupt or incomplete, or the installed "
               "7-Zip/p7zip may be too old to open this image. Verify the ISO "
               "checksum or download it again, and upgrade p7zip (p7zip-full)."
               % (iso_name, returncode))
    if detail:
        message += ' 7-Zip said: %s' % detail
    return message


def list_iso(iso_link, suppress_out=True, expose_exception=False):
    """
    List the content of ISO files. It does'nt work with non 'utf' characters (simply ignores them).
    :param iso_link:Path to ISO link
    :param suppress_out: Kept for backwards compatibility; stderr is always captured.
    :return: Path to files and directories as a list
    """
    if not os.path.exists(iso_link):
        gen.log('Path to ISO link does not exist.')
        return False
    else:
        file_list = []
        _cmd = _7zip + ' l ' + gen.quote(iso_link)
        try:
            _cmd_out = subprocess.check_output(_cmd, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                                               shell=True).decode('utf-8', 'ignore').splitlines()
        except subprocess.CalledProcessError as exc:
            message = describe_list_failure(iso_link, exc.returncode,
                                            _decode_output(getattr(exc, 'stderr', b'')),
                                            _decode_output(getattr(exc, 'output', b'')))
            gen.log(message)
            if expose_exception:
                raise RuntimeError(message) from exc
            _cmd_out = ''
        except Exception as e:
            gen.log(e)
            if expose_exception:
                raise
            _cmd_out = ''
        for line in _cmd_out:
            if '...' in line:
                line = line.split()
                _path = line[-1]
                file_list.append(_path)
        return file_list


def test_iso(iso_link, suppress_out=True):
    """
    Function to test if ISO file is corrupted. Relying only on 7zip.
    :param iso_link: Path to ISO file
    :return: True if test is positive
    """
    # 7z t /path/to/iso/file.iso
    # return value : 0 No error
    # return value : 1 Warning (Non fatal error(s))
    # return value : 2 Fatal error
    # return value : 7 Command line error
    # return value : 8 Not enough memory for operation
    # return value : 255 User stopped the process

    if platform.system() == 'Windows':
        if suppress_out is True:
            suppress_out = ' > nul'
    else:
        if suppress_out is True:
            suppress_out = ' > /dev/null'

    _cmd = _7zip + ' t ' + iso_link + suppress_out

    gen.log('Executing ==> ' + _cmd)

    rc = subprocess.call(_cmd, shell=True)

    return bool(rc in [0, 1])

def test_extraction():
    import shutil

    src = 'c:/Users/shinj/Downloads/clonezilla-live-2.5.2-31-amd64.iso'
    tmp_dir = 'c:/Users/shinj/Documents/tmp'
    for subdir, pattern in [
            ('single_string', 'EFI/'),
            ('single_list', ['EFI/']),
            ('multi', ['EFI/', 'syslinux/']),
            ('all', None) ]:
        dest_dir = os.path.join(tmp_dir, subdir)
        if os.path.exists(dest_dir):
            shutil.rmtree(dest_dir)
        os.mkdir(dest_dir)
        args = [src, dest_dir]
        if pattern is not None:
            args.append(pattern)
        print ('Calling extract_iso(%s)' % args)
        extract_iso(*args)

if __name__ == '__main__':
    # slitaz-4.0.iso
    # ubuntu-16.04-desktop-amd64.iso
    # avg_arl_cdi_all_120_160420a12074.iso
    # haiku-nightly.iso
    # Hiren_BootCD.iso
    file_list = list_iso('../../ubuntu_14_04_backup/Downloads/clonezilla-live-2.4.2-32-amd64.iso')
    for f in file_list:
        print(f)
