set -eu
sha256sum -c lean206/metadata.sha256
dotnet build lean206/src/Et206.csproj -c Release -o "$PWD/engine206" -v quiet
sed -e 's/BasicTemplateFrameworkAlgorithm/Perseo206/g' -e "s|../../../Data/|$PWD/Data/|g" -e 's/QuantConnect.Algorithm.CSharp.dll/Et206.dll/g' -e 's/"force-exchange-always-open": false/"force-exchange-always-open": true/g' Launcher/config.json >engine206/config.json
