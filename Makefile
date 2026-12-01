SHELL := /bin/bash
.DEFAULT_GOAL := build

# Version comes from the git tag, e.g. v1.0.0 -> 1.0.0.
VERSION := $(shell git describe --tags --abbrev=0 2>/dev/null | sed 's/^v//')
ifeq ($(strip $(VERSION)),)
VERSION := 0.0.0-dev
endif

BUNDLE_NAME := Persian English Dictionary - فرهنگ‌نامه فارسی انگلیسی
BUNDLE      := $(BUNDLE_NAME).dictionary

BUILD_DIR   := build
BUILD_STAMP := $(BUILD_DIR)/.built
OBJECTS_DIR := $(BUILD_DIR)/objects
DIST_DIR    := dist
ZIP         := $(DIST_DIR)/Persian-English-Dictionary.zip
DMG         := $(DIST_DIR)/Persian-English-Dictionary.dmg
SUMS        := $(DIST_DIR)/SHA256SUMS

DDK ?= /Library/Developer/Extras/Dictionary Development Kit
DESTINATION_FOLDER ?= $(HOME)/Library/Dictionaries
DICTIONARIES_DIR ?= /Library/Dictionaries
BUNDLE_ICON := packaging/dmg/icon.icns

# The DMG always shows the Dictionaries drop target. If /Library/Dictionaries
# is missing on a user's Mac, the background art and README explain what to do.
DMG_BACKGROUND := packaging/dmg/bg.png
DMG_EXTRA_ICON := --icon "Dictionaries" 540 205

.PHONY: all build install uninstall zip dmg dist clean check-tools

all: build

build: $(BUILD_STAMP)

$(BUILD_STAMP): $(BUILD_DIR)/Info.generated.plist \
		$(wildcard data/*.xml) \
		$(BUILD_DIR)/DefaultStyle.css $(BUILD_DIR)/Info.plist $(BUILD_DIR)/Makefile \
		$(BUNDLE_ICON) scripts/apply_bundle_icon.sh
	python3 scripts/assemble.py --out "$(BUILD_DIR)/Persian-English-Dictionary.xml"
	xmllint --noout "$(BUILD_DIR)/Persian-English-Dictionary.xml"
	$(MAKE) -C "$(BUILD_DIR)" all \
		DICT_BUILD_TOOL_DIR="$(DDK)" \
		PLIST_PATH="Info.generated.plist"
	scripts/apply_bundle_icon.sh "$(OBJECTS_DIR)/$(BUNDLE)" "$(BUNDLE_ICON)"
	@touch "$@"

$(BUILD_DIR)/Info.generated.plist: $(BUILD_DIR)/Info.plist
	sed 's|<string>1.0</string>|<string>$(VERSION)</string>|' "$<" > "$@"

install: build
	@mkdir -p "$(DESTINATION_FOLDER)"
	ditto --noextattr --norsrc "$(OBJECTS_DIR)/$(BUNDLE)" "$(DESTINATION_FOLDER)/$(BUNDLE)"
	@touch "$(DESTINATION_FOLDER)"
	@echo "Installed $(BUNDLE) into $(DESTINATION_FOLDER)"

uninstall:
	rm -rf "$(DESTINATION_FOLDER)/$(BUNDLE)"
	@touch "$(DESTINATION_FOLDER)"
	@echo "Removed $(BUNDLE) from $(DESTINATION_FOLDER)"

zip: build
	@mkdir -p "$(DIST_DIR)"
	@rm -f "$(ZIP)"
	ditto -c -k --norsrc --noextattr --keepParent "$(OBJECTS_DIR)/$(BUNDLE)" "$(ZIP)"
	@echo "Created $(ZIP)"

dmg: build $(DMG_BACKGROUND)
	@mkdir -p "$(DIST_DIR)"
	@rm -f "$(DMG)"
	@rm -rf "$(BUILD_DIR)/dmg"
	@mkdir -p "$(BUILD_DIR)/dmg"
	@ditto "$(OBJECTS_DIR)/$(BUNDLE)" "$(BUILD_DIR)/dmg/$(BUNDLE)"
	ln -sfn "$(DICTIONARIES_DIR)" "$(BUILD_DIR)/dmg/Dictionaries"
	create-dmg --volname "Persian English Dictionary" \
		--background "$(DMG_BACKGROUND)" \
		--window-pos 200 120 --window-size 720 440 \
		--icon-size 120 --text-size 14 \
		--icon "$(BUNDLE)" 170 205 \
		$(DMG_EXTRA_ICON) \
		--hide-extension "$(BUNDLE)" \
		--no-internet-enable \
		"$(DMG)" "$(BUILD_DIR)/dmg"
	@echo "Created $(DMG)"

dist: zip dmg
	cd "$(DIST_DIR)" && shasum -a 256 \
		"$(notdir $(ZIP))" "$(notdir $(DMG))" > "$(notdir $(SUMS))"
	@echo "Created $(SUMS)"
	@ls -lh "$(DIST_DIR)"

clean:
	rm -rf "$(OBJECTS_DIR)" "$(BUILD_DIR)/dmg" \
		"$(BUILD_DIR)/Persian-English-Dictionary.xml" \
		"$(BUILD_DIR)/Info.generated.plist" "$(BUILD_STAMP)" "$(DIST_DIR)"

check-tools:
	@test -x "$(DDK)/bin/build_dict.sh" || (echo "Missing Dictionary Development Kit: $(DDK)" && exit 1)
	@command -v create-dmg >/dev/null || (echo "Missing create-dmg" && exit 1)
	@command -v xmllint >/dev/null || (echo "Missing xmllint" && exit 1)
	@command -v python3 >/dev/null || (echo "Missing python3" && exit 1)
	@echo "All build tools found."
