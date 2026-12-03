#!/bin/bash
# Prints the GitHub release notes for the current version of a chart.
#
# The notes compare against the chart's own previous release, list only the commits that touched
# the chart, and expand appVersion and dependency bumps into the upstream release notes they pull
# in, so an "observe-agent 2.18.0 -> 2.19.0" bump shows what changed in the agent.
#
# Requires git with tags fetched, yq, and an authenticated gh.

set -euo pipefail

if [ $# -lt 1 ]; then
    echo "Usage: $0 <chart> [ref]" >&2
    exit 1
fi

CHART=$1
REF=${2:-HEAD}
REPO=observeinc/helm-charts
CHART_YAML=charts/$CHART/Chart.yaml

# GitHub repo whose v-prefixed release tags match the chart's appVersion.
case $CHART in
    agent) APP_REPO=observeinc/observe-agent ;;
    events) APP_REPO=observeinc/kube-state-events ;;
    *) APP_REPO= ;;
esac

chart_yaml_at() {
    git show "$1:$CHART_YAML"
}

# Prints "name version repository" for each distinct dependency.
deps_at() {
    chart_yaml_at "$1" | yq '(.dependencies // [])[] | .name + " " + .version + " " + .repository' | sort -u
}

# Succeeds if version $2 is newer than version $1.
is_upgrade() {
    [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" = "$2" ]
}

# Prints the versions of the $2-prefixed release tags in GitHub repo $1 that are newer than $3, up
# to and including $4.
versions_between() {
    local repo=$1 prefix=$2 old=$3 new=$4
    {
        gh api --paginate "repos/$repo/git/matching-refs/tags/$prefix" --jq '.[].ref' 2>/dev/null \
            | sed -n -E "s#^refs/tags/$prefix([0-9]+\.[0-9]+\.[0-9]+)\$#\1#p" || true
        printf '%s\n%s\n' "$old" "$new"
    } | sort -V -u | awk -v old="$old" -v new="$new" 'found { print } $0 == old { found = 1 } $0 == new { exit }'
}

release_body() {
    gh release view "$2" --repo "$1" --json body --jq .body 2>/dev/null || true
}

# Rewrites the groups of a goreleaser changelog as list items that link to repo $1, dropping the
# "Others" group (chores, CI, and tooling).
goreleaser_items() {
    awk -v repo="$1" '
        /^### / { keep = ($0 !~ /^### Others/); if (keep) print "\n#### " substr($0, 5); next }
        keep && /^\* / {
            sub(/^\* [0-9a-f]+: /, "* ")
            sub(/ \(@[^)]*\)$/, "")
            gsub(/\(#/, "(" repo "#")
            print
        }
    '
}

# Prints the pull requests under the first "What's Changed" heading of a GitHub-generated body,
# skipping chores and CI changes.
whats_changed_items() {
    awk '
        /^## What.s Changed/ { inside = 1; next }
        /^#/ && inside { exit }
        inside && /^\* / && tolower($0) !~ /^\* \[?(chore|ci)[]:(]/ { sub(/ by @[^ ]+ in /, " in "); print }
    '
}

# Maps a Helm repository URL to the GitHub repo that publishes its charts.
github_repo_for() {
    local url=${1%/}
    case $url in
        file://*) echo "$REPO" ;;
        https://*.github.io/*)
            url=${url#https://}
            echo "${url%%.github.io/*}/${url#*.github.io/}"
            ;;
    esac
}

chart_changes() {
    git log --no-merges --reverse --format='%s' "$PREV_TAG..$REF" -- "charts/$CHART" | awk '
        /^[a-z]+(\([^)]*\))?!:/ { breaking = breaking "* " $0 "\n"; next }
        /^feat[(:]/ { feat = feat "* " $0 "\n"; next }
        /^fix[(:]/ { fix = fix "* " $0 "\n"; next }
        { other = other "* " $0 "\n" }
        END {
            if (breaking) printf "\n### Breaking Changes\n%s", breaking
            if (feat) printf "\n### Features\n%s", feat
            if (fix) printf "\n### Bug Fixes\n%s", fix
            if (other) printf "\n### Other\n%s", other
        }
    '
}

app_changes() {
    local old new version items
    old=$(chart_yaml_at "$PREV_TAG" | yq '.appVersion // ""')
    new=$(chart_yaml_at "$REF" | yq '.appVersion // ""')
    old=${old#v}
    new=${new#v}
    if [ -z "$APP_REPO" ] || [ -z "$old" ] || ! is_upgrade "$old" "$new"; then
        return
    fi

    printf '\n## %s %s → %s\n' "${APP_REPO#*/}" "$old" "$new"
    for version in $(versions_between "$APP_REPO" v "$old" "$new"); do
        printf '\n### [v%s](https://github.com/%s/releases/tag/v%s)\n' "$version" "$APP_REPO" "$version"
        items=$(release_body "$APP_REPO" "v$version" | goreleaser_items "$APP_REPO")
        if [ -n "$items" ]; then
            printf '%s\n' "$items"
        fi
    done
}

dependency_changes() {
    local name version repo old gh_repo upstream items header_printed=
    while read -r name version repo; do
        old=$(deps_at "$PREV_TAG" | awk -v n="$name" -v r="$repo" '$1 == n && $3 == r { print $2; exit }')
        if [ "$old" = "$version" ]; then
            continue
        fi
        if [ -z "$header_printed" ]; then
            printf '\n## Dependency updates\n'
            header_printed=1
        fi
        if [ -z "$old" ]; then
            printf '\n* Added `%s` %s\n' "$name" "$version"
            continue
        fi
        printf '\n* `%s` %s → %s\n' "$name" "$old" "$version"
        gh_repo=$(github_repo_for "$repo")
        if [ -z "$gh_repo" ] || ! is_upgrade "$old" "$version"; then
            continue
        fi
        printf '\n<details>\n<summary>Upstream changes</summary>\n'
        for upstream in $(versions_between "$gh_repo" "$name-" "$old" "$version"); do
            printf '\n[%s-%s](https://github.com/%s/releases/tag/%s-%s)\n' "$name" "$upstream" "$gh_repo" "$name" "$upstream"
            items=$(release_body "$gh_repo" "$name-$upstream" | whats_changed_items)
            if [ -n "$items" ]; then
                printf '\n%s\n' "$items"
            fi
        done
        printf '\n</details>\n'
    done < <(deps_at "$REF")
}

VERSION=$(chart_yaml_at "$REF" | yq '.version')
TAG=$CHART-$VERSION
PREV_TAG=$(git tag -l "$CHART-*" --merged "$REF" | grep -E "^$CHART-[0-9]+\.[0-9]+\.[0-9]+\$" | grep -vxF "$TAG" | sort -V | tail -1 || true)

chart_yaml_at "$REF" | yq '.description'

if [ -z "$PREV_TAG" ]; then
    printf '\nInitial release.\n'
    exit 0
fi

printf '\n## Changes in this chart\n'
changes=$(chart_changes)
if [ -z "$changes" ]; then
    changes=$'\nNo changes to the chart files.'
fi
printf '%s\n' "$changes"
app_changes
dependency_changes
printf '\n**Full Changelog**: https://github.com/%s/compare/%s...%s\n' "$REPO" "$PREV_TAG" "$TAG"
