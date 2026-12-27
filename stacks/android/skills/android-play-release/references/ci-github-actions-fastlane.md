# Android CI/CD: GitHub Actions and Fastlane

Read when: writing CI for build/test/lint and Play deployment, handling signing secrets, automating versioning. Action versions drift: pin current majors (verify on each action's releases page).

## PR workflow
```yaml
name: ci
on: { pull_request: {}, push: { branches: [main] } }
concurrency: { group: ci-${{ github.ref }}, cancel-in-progress: true }
jobs:
  verify:
    runs-on: ubuntu-latest
    timeout-minutes: 40
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: 21 }
      - uses: gradle/actions/setup-gradle@v4          # caching + dependency graph; pin to current major (verify)
      - run: ./gradlew lintDebug detekt ktlintCheck testDebugUnitTest assembleDebug --configuration-cache
      - uses: actions/upload-artifact@v4
        if: always()
        with: { name: reports, path: "**/build/reports/**" }
  instrumented:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: 21 }
      - uses: gradle/actions/setup-gradle@v4
      - run: |
          echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' | sudo tee /etc/udev/rules.d/99-kvm4all.rules
          sudo udevadm control --reload-rules && sudo udevadm trigger --name-match=kvm
      - run: ./gradlew pixel8api35DebugAndroidTest -Pandroid.testoptions.manageddevices.emulator.gpu=swiftshader_indirect
```
Managed devices (defined in Gradle) keep local and CI identical. Run instrumented tests on `push` to main or nightly if PR time matters.

## Release workflow (tag -> internal track)
```yaml
name: release
on: { push: { tags: ["v*"] } }
jobs:
  play:
    runs-on: ubuntu-latest
    environment: production          # requires reviewer approval in GitHub environment settings
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: 21 }
      - uses: gradle/actions/setup-gradle@v4
      - name: Decode keystore
        run: echo "$KEYSTORE_B64" | base64 -d > "$RUNNER_TEMP/upload.jks"
        env: { KEYSTORE_B64: "${{ secrets.UPLOAD_KEYSTORE_B64 }}" }
      - name: Bundle
        run: ./gradlew :app:bundleRelease -PversionName="${GITHUB_REF_NAME#v}"
        env:
          KEYSTORE_PATH: ${{ runner.temp }}/upload.jks
          KEYSTORE_PASSWORD: ${{ secrets.KEYSTORE_PASSWORD }}
          KEY_ALIAS: ${{ secrets.KEY_ALIAS }}
          KEY_PASSWORD: ${{ secrets.KEY_PASSWORD }}
          BUILD_NUMBER: ${{ github.run_number }}
      - uses: r0adkll/upload-google-play@v1             # verify current major
        with:
          serviceAccountJsonPlainText: ${{ secrets.PLAY_SERVICE_ACCOUNT_JSON }}
          packageName: com.example.app
          releaseFiles: app/build/outputs/bundle/release/app-release.aab
          track: internal
          status: completed
          mappingFile: app/build/outputs/mapping/release/mapping.txt
          debugSymbols: app/build/intermediates/merged_native_libs/release/mergeReleaseNativeLibs/out/lib
```
- Release builds use `versionCode` from `BUILD_NUMBER` (must exceed all previous uploads: offset it if you migrate CI).
- Signing material lives only in repository/environment **secrets**; the service account has the minimal Play Console role (Release manager for one app). Never echo secrets; mask derived values.
- Promote internal -> production manually in the Console or via a separate manually triggered `workflow_dispatch` job (`track: production`, `userFraction: 0.05`, `status: inProgress`).
- `environment: production` + required reviewers = human approval.

## Gradle Play Publisher alternative
Plugin `com.github.triplet.play`: `play { track.set("internal"); defaultToAppBundles.set(true); serviceAccountCredentials.set(file(...)) }`; `./gradlew publishReleaseBundle` and `promoteReleaseArtifact --from-track internal --promote-track production --release-status inProgress --user-fraction 0.05` (verify tasks for your plugin version). Listing text from `src/main/play/`.

## Fastlane
```ruby
# fastlane/Fastfile
default_platform(:android)
platform :android do
  lane :test do; gradle(task: "testDebugUnitTest lintDebug"); end
  lane :beta do
    gradle(task: "bundle", build_type: "Release")
    upload_to_play_store(track: "internal", aab: lane_context[SharedValues::GRADLE_AAB_OUTPUT_PATH], skip_upload_metadata: true)
  end
  lane :promote do; upload_to_play_store(track: "internal", track_promote_to: "production", rollout: "0.05", skip_upload_apk: true, skip_upload_aab: true); end
end
```
`Appfile`: `json_key_file` path from env, `package_name`. Use `bundle exec fastlane` with a pinned Gemfile. Metadata/screenshots under `fastlane/metadata/android/<locale>/` via `fastlane supply init`.

## Versioning
```kotlin
val tag = providers.exec { commandLine("git", "describe", "--tags", "--abbrev=0") }.standardOutput.asText.map(String::trim)
```
Keep `versionName` from the tag, `versionCode` from CI counter; both through Gradle properties or env, never edited by hand per release. Commit a `version.properties` only if CI cannot compute it.

## Secrets and supply chain
- Pin actions by commit SHA for third-party actions; Dependabot for actions and Gradle; `gradle/actions/wrapper-validation` verifies wrapper JAR.
- Dependency verification (`gradle/verification-metadata.xml`) for high-assurance builds: `./gradlew --write-verification-metadata sha256`.
- Fork PRs get no secrets (`pull_request` not `pull_request_target`).
- Rotate service-account keys; prefer Workload Identity Federation (OIDC) to a Google service account over long-lived JSON where available (verify with Play API docs).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `Keystore was tampered with, or password was incorrect` | wrong secret/base64 newline | re-encode with `base64 -w0` |
| Play API 403 | service account lacks app permission or API not enabled | grant in Play Console > Users and permissions |
| Upload ok but not visible | release status draft/app in draft | complete app content; use `status: completed` on test tracks |
| CI slow | no caches, cold daemon | setup-gradle caching, build cache, split jobs |
| Emulator tests flaky | animations/boot race | managed devices, `animationsDisabled`, retries per test class |

## Checklist
- [ ] PR CI runs lint, unit tests, assemble with caching
- [ ] Release job gated by environment approval; secrets only in CI
- [ ] versionCode/versionName automated; mapping + symbols uploaded
- [ ] Production promotion is a deliberate manual step
