# Project Description

a simple text base meter for claude usage written in python.

## Implementation

use python click for argument processing and UI

## Operation

- shows claude plan usage in a text console.
- get usage from the claude.ai using the users account.
- show the different limits with the name, reset time, and ascii-graph of the usage percentage as well as a numerical presentation
- update the display every 5 seconds which can be overridden with an --update-period flag. if the flag is 0, the limits are displayed and the command exits

## README.md

- contains a description of the claude-usage command
- instructions for initial setup and use
- examples of using it with the different options

## Deployment

the build will be deployed on pypi and will provide the claude-usage script when installed.
