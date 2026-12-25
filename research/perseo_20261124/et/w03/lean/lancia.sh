set -eu
sha256sum -c lean206/metadata.sha256
dotnet build W03/lean/src/Et206.csproj -c Release -o "$PWD/engine03" -v quiet
sed -e 's/BasicTemplateFrameworkAlgorithm/Perseo206/g' -e "s|../../../Data/|$PWD/Data/|g" -e 's/QuantConnect.Algorithm.CSharp.dll/Et206.dll/g' -e 's/"force-exchange-always-open": false/"force-exchange-always-open": true/g' Launcher/config.json >engine03/config.json
mkdir -p W03/lean/out
export ET206_OUT="$PWD/W03/lean/out" DOTNET_PROCESSOR_COUNT=2
for AREA in TR USA EU; do
 export AREA
 mask=-1; if [[ "$AREA" == TR ]]; then mask=3; fi
 for k in R E; do
  tag=$AREA$k
  export ET206_TAG=UNICA_${mask}_$tag ET206_DATA="$PWD/feed03/$tag"
  (cd engine03; timeout 65 dotnet exec --runtimeconfig Et206.runtimeconfig.json --depsfile Et206.deps.json QuantConnect.Lean.Launcher.dll </dev/null > "$ET206_OUT/$tag.log" 2>&1; grep ET206_OK Perseo206-log.txt; ! grep -q 'ERROR::' "$ET206_OUT/$tag.log" || exit 1)
 done
done
