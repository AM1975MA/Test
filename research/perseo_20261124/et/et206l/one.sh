set -eu
export ET206_DATA="$PWD/Data" ET206_TAG="$1" ET206_OUT="$PWD/results206/lean" DOTNET_PROCESSOR_COUNT=2
dir="$PWD/results206/logs/$1"
mkdir -p "$dir"
run=$(mktemp -d "$dir/job.XXXXXX")
cp -al engine206/. "$run/"
cd "$run"
dotnet exec --runtimeconfig Et206.runtimeconfig.json --depsfile Et206.deps.json QuantConnect.Lean.Launcher.dll </dev/null >"$dir/run.log" 2>&1
grep ET206_OK Perseo206-log.txt
! grep -q 'ERROR::' "$dir/run.log" || exit 1
cp Perseo206-{order-events.json,log.txt,summary.json} "$dir/"
cd "$dir"
rm -r -- "$run"
