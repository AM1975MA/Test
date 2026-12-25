set -eu
export DOTNET_CLI_TELEMETRY_OPTOUT=1
dotnet build W02/lean/src/Et206.csproj -c Release -o "$PWD/engine02" -v quiet
sed -e 's/BasicTemplateFrameworkAlgorithm/Perseo206/g' -e "s|../../../Data/|$PWD/Data/|g" -e 's/QuantConnect.Algorithm.CSharp.dll/Et206.dll/g' -e 's/"force-exchange-always-open": false/"force-exchange-always-open": true/g' Launcher/config.json >engine02/config.json
export ET206_DATA="$PWD/dati02" ET206_OUT="$PWD/W02/lean/out" DOTNET_PROCESSOR_COUNT=2
for market in TR USA EU; do
 for v in N NR M R; do
  export W02_DIR="$market$v"
  mask=-1; if [[ "$market" = TR ]];then mask=3;fi
  export ET206_TAG=PARI_${mask}_$W02_DIR
  (cd engine02; timeout 65 dotnet exec --runtimeconfig Et206.runtimeconfig.json --depsfile Et206.deps.json QuantConnect.Lean.Launcher.dll </dev/null > "$ET206_OUT/$W02_DIR.log" 2>&1; grep ET206_OK Perseo206-log.txt; ! grep -q 'ERROR::' "$ET206_OUT/$W02_DIR.log" || exit 1)
 done
done
