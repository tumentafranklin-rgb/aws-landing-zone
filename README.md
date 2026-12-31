# AWS Landing Zone

A personal project: a private AWS network built with CloudFormation and
updated by GitLab, with no AWS keys saved in GitLab.

![Network map](docs/network-map.png)

## What it does

- **Network:** one VPC across two zones, with public and private subnets.
  The private subnets have no route to the internet.
- **Access:** GitLab signs in with OIDC and gets a pass that lasts one hour
  at most. Only the `main` branch of this project can use it.
- **Limits:** the deploy role can manage this network, but its policy does
  not allow servers, NAT gateways or load balancers.
- **Runner:** jobs run on my own GitLab Runner, using Docker.

## How a change reaches AWS

1. Every push is checked with cfn-lint and three network safety tests.
2. On `main`, a person must click deploy.
3. GitLab gets a temporary pass and updates the CloudFormation stack.

![Successful deploy](docs/gitlab-pipeline.png)

## Stopping an unsafe change

I made a branch that gave the private subnets a route to the internet.
cfn-lint accepts that change because it is written correctly. The pipeline
failed, and the change was not merged.

![Blocked change](docs/blocked-change.png)

## A problem I solved

My first access stack failed because the account already had an OIDC
connection to GitLab, and AWS allows only one. I kept it, since another
project might depend on it, and changed my template to share it.

## Run the checks

    pip install -r requirements.txt
    cfn-lint templates/*.yaml iam/*.yaml
    python -m pytest -q tests

## Limits

- This is a network only. No application runs in it.
- The runner can control Docker on its machine, so I use it only for this
  project.
