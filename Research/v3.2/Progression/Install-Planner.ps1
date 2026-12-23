#requires -version 5.1
[CmdletBinding()]
param([string[]]$Only = @(), [switch]$Apply,
      [string]$Source = (Join-Path $PSScriptRoot 'Planner_Install'),
      [string]$Destination = (Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games/Path of Exile 2/BuildPlanner'))
# Offline. No execution policy changes, elevation, removal or overwrite of existing builds.
$ErrorActionPreference='Stop'
function Path-NoLinks([string]$p) {
    $full=[IO.Path]::GetFullPath($p)
    $cursor=$full
    while($cursor) {
        if(Test-Path -LiteralPath $cursor) {
            $entry=Get-Item -LiteralPath $cursor -Force
            if(([int]$entry.Attributes -band [int][IO.FileAttributes]::ReparsePoint) -ne 0) { throw "Refusing reparse path: $cursor" }
        }
        $next=[IO.Directory]::GetParent($cursor)
        if ($null -eq $next) { break }; $cursor=$next.FullName
    }
    return $full
}
function Hash([string]$p) { return (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
$backup=$null
try {
    $Source=Path-NoLinks $Source; $Destination=Path-NoLinks $Destination
    $parent=[IO.Directory]::GetParent($Destination)
    if(([IO.Path]::GetFileName($Destination) -ine 'BuildPlanner') -or $parent.Name -ine 'Path of Exile 2' -or -not $parent.Exists){ throw 'Choose BuildPlanner under your existing Path of Exile 2 preferences folder.' }
    $sep=[IO.Path]::DirectorySeparatorChar
    if($Source -ieq $Destination -or $Source.StartsWith($Destination+$sep,[StringComparison]::OrdinalIgnoreCase) -or $Destination.StartsWith($Source+$sep,[StringComparison]::OrdinalIgnoreCase)){throw 'Source and destination overlap.'}
    $manifest=Path-NoLinks (Join-Path $Source MANIFEST.csv);$rows=@(Import-Csv -LiteralPath $manifest -Encoding UTF8)
    if(-not $rows.Count){throw 'Empty manifest'}
    $seen=@{};$want=@{};$existing=@{};$new=@()
    foreach($n in $Only){$want[$n]=$true}
    foreach($r in $rows){
        $n=$r.filename
        if($n -notmatch '^[a-zA-Z0-9][a-zA-Z0-9_.-]*\.build$' -or $n -match '^(con|prn|aux|nul|com[1-9]|lpt[1-9])\.' -or $seen.ContainsKey($n)){throw "Duplicate or unsafe name: $n"}
        $s=Path-NoLinks (Join-Path $Source $n)
        if($r.sha256 -notmatch '^[0-9a-f]{64}$' -or (Hash $s) -ne $r.sha256){throw "Bad checksum: $n"}
        $obj=[IO.File]::ReadAllText($s) | ConvertFrom-Json
        if([string]::IsNullOrWhiteSpace($obj.name)){throw "Invalid build: $n"}
        $seen[$n]=$true
    }
    foreach($f in @(Get-ChildItem -LiteralPath $Source -Force | Where-Object { $_.Extension -ieq '.build' })){if(-not $seen.ContainsKey($f.Name)){throw "Unlisted file: $($f.Name)"}}
    foreach($n in $Only){if(-not $seen.ContainsKey($n)){throw "Unknown selection: $n"}}
    if([IO.Directory]::Exists($Destination)){
        foreach($f in @(Get-ChildItem -LiteralPath $Destination -Force | Where-Object {$_.Extension -ieq '.build'})){
            [void](Path-NoLinks $f.FullName)
            if($f.PSIsContainer -or $existing.ContainsKey($f.Name)){throw "Not a unique regular file: $($f.Name)"}
            $existing[$f.Name]=$f
        }
    }
    foreach($r in $rows){
        $n=$r.filename; if($want.Count -gt 0 -and -not $want.ContainsKey($n)){continue}
        if($existing.ContainsKey($n)){
            if((Hash ($existing[$n].FullName)) -eq $r.sha256){Write-Output "IDENTICAL $n"}else{Write-Output "CONFLICT-SKIP $n"}
        }else{Write-Output "NEW $n";$new+=@($r)}
    }
    if(-not $Apply -or $new.Count -eq 0){return}
    $size=0L;foreach($f in $existing.Values){$size+=$f.Length};foreach($r in $new){$size+=([IO.FileInfo](Join-Path $Source $r.filename)).Length}
    $drive=[IO.DriveInfo]::new([IO.Path]::GetPathRoot($Destination))
    $reserve=16MB;if($env:SystemDrive -and $drive.Name.TrimEnd('\') -ieq $env:SystemDrive){$reserve=5GB}
    if($drive.AvailableFreeSpace -lt ($reserve+$size)){throw 'Not enough free space for backup and files.'}
    $backup=Join-Path $parent.FullName ('KitavaPlannerBackup-'+[DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ')+'-'+[Guid]::NewGuid().ToString('N'))
    [void](New-Item -ItemType Directory -Path $backup -ErrorAction Stop)
    $receipt=Join-Path $backup 'RECEIPT.jsonl'
    foreach($f in $existing.Values){
        $b=Join-Path $backup $f.Name;[IO.File]::Copy($f.FullName,$b,$false)
        $h=Hash $b;if($h -ne (Hash $f.FullName)){throw "Backup verification failed: $($f.Name)"}
        Add-Content -LiteralPath $receipt -Encoding UTF8 -Value (@{backup=$f.Name;sha256=$h}|ConvertTo-Json -Compress)
    }
    [void][IO.Directory]::CreateDirectory($Destination)
    foreach($r in $new){
        $n=$r.filename;$final=Join-Path $Destination $n
        if(Test-Path -LiteralPath $final){Write-Output "CONCURRENT-SKIP $n";continue}
        $temp=Join-Path $Destination ([Guid]::NewGuid().ToString('N')+'.kitava-tmp')
        try {
            [IO.File]::Copy((Join-Path $Source $n),$temp,$false)
            if((Hash $temp) -ne $r.sha256){throw "Staging verification failed: $n"}
            # The two-argument overload refuses an existing destination.
            [IO.File]::Move($temp,$final)
            if((Hash $final) -ne $r.sha256){throw "Destination verification failed: $n"}
            Add-Content -LiteralPath $receipt -Encoding UTF8 -Value (@{added=$n;sha256=$r.sha256}|ConvertTo-Json -Compress)
        } finally {
            if([IO.File]::Exists($temp)){[IO.File]::Delete($temp)} # only our newly generated temp
        }
    }
    Write-Output "BACKUP: $backup"
} catch {
    if($backup){[Console]::Error.WriteLine("Partial run: check receipt and backup in $backup")}
    throw
}
