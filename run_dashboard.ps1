Set-Location $PSScriptRoot
$venvStreamlit = Join-Path $PSScriptRoot ".venv\Scripts\streamlit.exe"
if (Test-Path $venvStreamlit) {
    & $venvStreamlit run app.py
} else {
    streamlit run app.py
}
