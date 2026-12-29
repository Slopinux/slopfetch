# Boot test of slopfetch: the SDK's test image runs it as root in a booted Slopinux (D-240).
set -e

info=$(slopfetch --no-color --no-logo)
echo "$info"
for line in "OS: Slopinux" "Kernel: $(uname -r)" "Shell: /bin/slopsh" "User: root"; do
    case "$info" in
        *"$line"*) ;;
        *) echo "boot.sl: slopfetch does not say '$line'"; exit 1 ;;
    esac
done

# What SPAM's directories look like with two packages of the system and one of the user (root here).
says() {
    now=$(slopfetch --no-color --no-logo)
    case "$now" in
        *"Packages: $1"*) echo "boot.sl: Packages: $1" ;;
        *) echo "boot.sl: not 'Packages: $1' but: $now"; exit 1 ;;
    esac
}
[ ! -e /var/lib/spam ]
says n/a
profile=/var/lib/spam/profiles/default
mkdir -p $profile/generations/g-1/aliases/one@1.0.0 $profile/generations/g-1/aliases/two@2.0.0
ln -s one@1.0.0 $profile/generations/g-1/aliases/one
ln -s generations/g-1 $profile/current
says 2
export HOME=/tmp/slopfetch-home
profile=$HOME/.local/share/spam/profiles/default
mkdir -p $profile/generations/g-1/aliases/own@1.0.0
ln -s generations/g-1 $profile/current
says 3

status=0
slopfetch --not-an-option || status=$?
if [ "$status" -ne 2 ]; then
    echo "boot.sl: an unknown option gives status $status, not 2"
    exit 1
fi
