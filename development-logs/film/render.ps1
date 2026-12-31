param([ValidateSet('draft','master')][string]$Mode='master',[string]$FFmpegPath=$env:FFMPEG)
$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    if (-not $FFmpegPath) {
        $installed=Get-Command ffmpeg -ErrorAction SilentlyContinue
        if ($installed) { $FFmpegPath=$installed.Source }
        else { throw 'FFmpeg was not found. Set -FFmpegPath or place ffmpeg on PATH.' }
    }
    if (-not (Test-Path -LiteralPath $FFmpegPath)) {throw '请用 -FFmpegPath 指定 ffmpeg.exe 的路径'}
    $env:FFMPEG=$FFmpegPath
    $env:PYTHONUTF8='1'
    $py='../ASTRA/backend/.venv/Scripts/python.exe'
    & $py -u src/film.py $Mode
    if ($LASTEXITCODE -ne 0) {throw '渲染失败'}
    $path=if ($Mode -eq 'master') {'work/candidate.mp4'} else {'work/draft.mp4'}
    python src/check.py $path
    if ($LASTEXITCODE -ne 0) {throw '视频校验失败'}
    Write-Output (Resolve-Path $path).Path
}
finally { Pop-Location }
