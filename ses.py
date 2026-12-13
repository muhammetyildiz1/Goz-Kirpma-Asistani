import subprocess
import threading
import base64
import winsound

#PowerShell'in arka planda çalıştıracağı kod: Türkçe sesi seçer, gelen her satırı okur
powershell_kodu = r"""
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
[Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType=WindowsRuntime] | Out-Null
$sentez = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$sentez.Voice = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.Language -eq 'tr-TR' } | Select-Object -First 1
while (($satir = [Console]::In.ReadLine()) -ne $null) {
    $metin = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($satir))
    $gorev = $asTask.MakeGenericMethod([Windows.Media.SpeechSynthesis.SpeechSynthesisStream]).Invoke($null, @($sentez.SynthesizeTextToStreamAsync($metin)))
    $gorev.Wait(-1) | Out-Null
    (New-Object System.Media.SoundPlayer([System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($gorev.Result))).PlaySync()
}
"""
ps_islem = None

def baslat():
    #PowerShell'i program başında bir kez açar
    global ps_islem
    kodlu = base64.b64encode(powershell_kodu.encode("utf-16-le")).decode()
    ps_islem = subprocess.Popen(["powershell", "-NoProfile", "-EncodedCommand", kodlu],
                                stdin=subprocess.PIPE, text=True,
                                creationflags=subprocess.CREATE_NO_WINDOW)
def sesli_oku(metin):
    #Metni PowerShell'e gönderir (Türkçe karakterler bozulmasın diye base64 ile)
    satir = base64.b64encode(metin.encode("utf-8")).decode()
    ps_islem.stdin.write(satir + "\n")
    ps_islem.stdin.flush()
def bip_cal(frekans, sure_ms, tekrar=1):
    def bip():
        for i in range(tekrar):
            winsound.Beep(frekans, sure_ms)
    threading.Thread(target=bip).start()