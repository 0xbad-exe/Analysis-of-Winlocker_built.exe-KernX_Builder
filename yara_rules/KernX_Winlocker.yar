rule KernX_Winlocker_Core
{
    meta:
        description = "KernX / Winlocker (#2 Kernx) unpacked .NET assembly: hard-coded crypto salts plus persistence, resource or lock-screen strings"
        author      = "0xbad-exe"
        date        = "2026-12-01"
        reference   = "decompiled executable"
        scope       = "file"
        confidence  = "high"    

    strings:
        $salt_code = "KernX_Lab" wide
        $salt_key  = "KernX_Salt_2026" wide
        $p_mutex      = "Global\\WinHostSvc_Session" wide
        $p_svc_create = "create WinHostSvc binPath= " wide
        $p_svc_fail   = "failure WinHostSvc reset= 86400 actions= restart/5000/restart/5000/restart/5000" wide
        $p_svc_disp   = "Windows Host Service" wide
        $p_agent_disp = "Windows Host Agent" wide
        $p_task       = "WindowsHostMaintenance" wide
        $p_runonce1   = "*!WinHostSvc" wide
        $p_runonce2   = "*!WinHostTemp" wide
        $p_run_agent  = "WinHostAgent" wide
        $p_tmp_copy   = "C:\\Windows\\Temp\\winhostsvc.exe" wide
        $p_main_exe   = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe" wide
        $p_launcher   = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winsvc.exe" wide
        $p_watchdog1  = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostctl.exe" wide
        $p_watchdog2  = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostmon.exe" wide
        $p_id_file    = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\sys_id.dat" wide
        $p_cd_key     = "Software\\Microsoft\\Windows\\CurrentVersion\\WinHost\\Countdown" wide
        $r_launcher  = "Winlocker___2_Kernx_.Payload.launcher.exe" ascii wide
        $r_watchdog  = "Winlocker___2_Kernx_.Payload.watchdog.exe" ascii wide
        $r_watchdog2 = "Winlocker___2_Kernx_.Payload.watchdog2.exe" ascii wide
        $o_handle  = "@AntiBurzui" wide
        $o_channel = "t.me/KernX_Lab" wide
        $l_en_head   = "Your files are locked!" wide
        $l_en_prompt = "Enter the unlock code:" wide
        $l_ru_head   = { 12 04 30 04 48 04 38 04 20 00 44 04 30 04 39 04 3B 04 4B 04 20 00 37 04 30 04 31 04 3B 04 3E 04 3A 04 38 04 40 04 3E 04 32 04 30 04 3D 04 4B 04 21 00 }
        $l_ru_prompt = { 12 04 32 04 35 04 34 04 38 04 42 04 35 04 20 00 3A 04 3E 04 34 04 20 00 34 04 3B 04 4F 04 20 00 40 04 30 04 37 04 31 04 3B 04 3E 04 3A 04 38 04 40 04 3E 04 32 04 3A 04 38 04 3A 00 }
        $l_ru_svc    = { 1E 04 31 04 35 04 41 04 3F 04 35 04 47 04 38 04 32 04 30 04 35 04 42 04 20 00 3F 04 3E 04 34 04 34 04 35 04 40 04 36 04 3A 04 43 04 20 00 43 04 37 04 3B 04 3E 04 32 04 4B 04 45 04 20 00 3F 04 40 04 3E 04 46 04 35 04 41 04 41 04 3E 04 32 04 20 00 38 04 20 00 41 04 38 04 41 04 42 04 35 04 3C 04 3D 04 4B 04 45 04 20 00 3A 04 3E 04 3C 04 3F 04 3E 04 3D 04 35 04 3D 04 42 04 3E 04 32 04 20 00 57 00 69 00 6E 00 64 00 6F 00 77 00 73 00 2E 00 }

    condition:
        uint16(0) == 0x5A4D and $salt_code and $salt_key and 2 of ($p_*, $r_*, $o_*, $l_*)
}

rule KernX_Winlocker_Persistence_Strings
{
    meta:
        description = "KernX-style install: WinHost service, task, Run/RunOnce and path strings; also catches payloads or variants with changed salts"
        author      = "0xbad-exe"
        date        = "2026-12-01"
        reference   = "decompiled executable"
        scope       = "file"
        confidence  = "medium"

    strings:
        $p_mutex      = "Global\\WinHostSvc_Session" wide
        $p_svc_create = "create WinHostSvc binPath= " wide
        $p_svc_fail   = "failure WinHostSvc reset= 86400 actions= restart/5000/restart/5000/restart/5000" wide
        $p_svc_disp   = "Windows Host Service" wide
        $p_agent_disp = "Windows Host Agent" wide
        $p_task       = "WindowsHostMaintenance" wide
        $p_runonce1   = "*!WinHostSvc" wide
        $p_runonce2   = "*!WinHostTemp" wide
        $p_run_agent  = "WinHostAgent" wide
        $p_tmp_copy   = "C:\\Windows\\Temp\\winhostsvc.exe" wide
        $p_main_exe   = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe" wide
        $p_launcher   = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winsvc.exe" wide
        $p_watchdog1  = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostctl.exe" wide
        $p_watchdog2  = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostmon.exe" wide
        $p_id_file    = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\sys_id.dat" wide
        $p_cd_key     = "Software\\Microsoft\\Windows\\CurrentVersion\\WinHost\\Countdown" wide

    condition:
        uint16(0) == 0x5A4D and 5 of them
}

rule KernX_Winlocker_Payload_Resources
{
    meta:
        description = "Manifest-resource / ReadEmbeddedResource names of the launcher and watchdog payloads"
        author      = "0xbad-exe"
        date        = "2026-12-01"
        reference   = "decompiled executable"
        scope       = "file"
        confidence  = "high"

    strings:
        $r_launcher  = "Winlocker___2_Kernx_.Payload.launcher.exe" ascii wide
        $r_watchdog  = "Winlocker___2_Kernx_.Payload.watchdog.exe" ascii wide
        $r_watchdog2 = "Winlocker___2_Kernx_.Payload.watchdog2.exe" ascii wide

    condition:
        uint16(0) == 0x5A4D and 2 of them
}

rule KernX_Winlocker_Operator_Strings
{
    meta:
        description = "Operator handle and Telegram channel shown on the KernX lock screen (patched per build; hunting rule)"
        author      = "0xbad-exe"
        date        = "2026-12-01"
        reference   = "decompiled executable"
        scope       = "file"
        confidence  = "low"

    strings:
        $o_handle  = "@AntiBurzui" wide
        $o_channel = "t.me/KernX_Lab" wide

    condition:
        uint16(0) == 0x5A4D and any of them
}

rule KernX_Winlocker_Memory
{
    meta:
        description = "KernX Winlocker in a process or memory dump (no MZ header needed): salts plus several install strings"
        author      = "0xbad-exe"
        date        = "2026-12-01"
        reference   = "decompiled executable"
        scope       = "memory"
        confidence  = "medium"

    strings:
        $salt_code = "KernX_Lab" wide
        $salt_key  = "KernX_Salt_2026" wide
        $p_mutex      = "Global\\WinHostSvc_Session" wide
        $p_svc_create = "create WinHostSvc binPath= " wide
        $p_svc_fail   = "failure WinHostSvc reset= 86400 actions= restart/5000/restart/5000/restart/5000" wide
        $p_svc_disp   = "Windows Host Service" wide
        $p_agent_disp = "Windows Host Agent" wide
        $p_task       = "WindowsHostMaintenance" wide
        $p_runonce1   = "*!WinHostSvc" wide
        $p_runonce2   = "*!WinHostTemp" wide
        $p_run_agent  = "WinHostAgent" wide
        $p_tmp_copy   = "C:\\Windows\\Temp\\winhostsvc.exe" wide
        $p_main_exe   = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe" wide
        $p_launcher   = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winsvc.exe" wide
        $p_watchdog1  = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostctl.exe" wide
        $p_watchdog2  = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostmon.exe" wide
        $p_id_file    = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\sys_id.dat" wide
        $p_cd_key     = "Software\\Microsoft\\Windows\\CurrentVersion\\WinHost\\Countdown" wide

    condition:
        $salt_code and $salt_key and 4 of ($p_*)
}

rule KernX_Encrypted_File
{
    meta:
        description = "File encrypted by KernX: header WLKR + 16-byte IV + AES-CBC blocks (size = 20 + 16*k, k >= 1)"
        author      = "0xbad-exe"
        date        = "2026-12-01"
        reference   = "decompiled executable"
        scope       = "file"
        confidence  = "medium"

    condition:
        filesize >= 36 and (filesize - 20) % 16 == 0 and uint32(0) == 0x524B4C57
}

rule KernX_Victim_ID_File
{
    meta:
        description = "sys_id.dat written by KernX: 'HW:' followed by 8 lower-case hex characters (11 bytes)"
        author      = "0xbad-exe"
        date        = "2026-12-01"
        reference   = "decompiled executable"
        scope       = "file"
        confidence  = "medium"

    condition:
        filesize == 11 and uint16(0) == 0x5748 and uint8(2) == 0x3A and
        for all i in (3..10) : ( (uint8(i) >= 0x30 and uint8(i) <= 0x39) or (uint8(i) >= 0x61 and uint8(i) <= 0x66) )
}
