set -eu
bash lean206/build.sh
for p in Cpost N NR M R; do
 export ET206_DATA="$PWD/dataUA/$p" ET206_TAG=U-A_3_UA$p ET206_OUT="$PWD/W02/lean/out" DOTNET_PROCESSOR_COUNT=2
 (cd engine206; timeout 75 dotnet exec --runtimeconfig Et206.runtimeconfig.json --depsfile Et206.deps.json QuantConnect.Lean.Launcher.dll </dev/null > "$ET206_OUT/UA$p.log" 2>&1; grep ET206_OK Perseo206-log.txt; ! grep -q 'ERROR::' "$ET206_OUT/UA$p.log" || exit 1)
done
