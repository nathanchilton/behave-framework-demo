# Behave Framework Demo

This project serves as a demonstration of using Behave, a Python framework for behavior-driven development (BDD), to automate scenarios in Gherkin syntax. It includes a simple page object model and utilizes Playwright for browser automation.

## Karate-like API testing in Python (POC)

This project now includes a proof of concept for using "Karate-style" syntax for API testing!

I am a long-time user of the [Karate](https://github.com/karatelabs/karate) framework.  I have introduced it at two different companies, taught others to use it, and I have seen excellent results when putting it to use.  My team members have been able to learn it quickly and have created large suites of tests with it.  We have used it effectively with both REST APIs and GraphQL APIs.  We have also used it effectively with both Selenium and Playwright, for automating a browser when testing the front end.

I really like working with Python and Playwright, but I immediately missed the simplicity of Karate tests, particularly for testing APIs, where high-level Given/When/Then does not really fit the need.  So, I started thinking about how I might be able to enable a similar style of testing, within a Python/Behave framework.

This is very much a proof of concept and not anywhere close to a full implementation of Karate's functionality.  However, with the small amount of code in `karate_style.py`, we have enough step definitions to start developing some basic API tests which can be constructed entirely as `.feature` files.

A key feature of this approach, is that it means not needing to choose between one style and another.  We can support *both!*  Within the same suite of tests (and even within any given scenario), we can make use of a combination of flexible, pre-defined, Karate-style steps and standard Gherkin/BDD steps (which will require some new "glue code" to make them work).

There are some example tests, to demonstrate this functionality, in `features/the_starwars_api/planets.feature`.

After following the instructions in the [Installation](#installation) section of this document, these "Karate-style" tests can be executed using the following command:

``` bash
behave -t @karate-style
```

Requests give up if the server sends nothing for 30 seconds. Change that with `request_timeout` (in seconds) in `behave.ini`, or with `behave -D request_timeout=5`.

### Example of a Karate-style scenario

Scenarios like this can be written and modified, without the need to write any new code:

``` Feature
  Background:
    # All the URLs in this feature file will use the following as the "base URL"
    * url "https://swapi.dev/api/planets"

  Scenario: /planets returns a list of all planets
    # Send a GET request to the URL defined in the background
    * method GET

    # Assert that the HTTP status code in the response is 200
    * status 200

    # Make some assertions about the content of the response
    * assert response.count == 60
    * assert response.results.length == 10

    # Validate top-level response
    * text context.jsonschema =
      """
      {
        "type": "object",
        "properties": {
          "count": {
            "type": "number"
          },
          "next": {
            "type": "string"
          },
          "previous": {
            "type": [
              "string",
              "null"
            ]
          },
          "results": {
            "type": "array"
          }
        }
      }
      """
    * validate response using jsonschema in context.jsonschema

    # Validate each of the values in the "results" array
    * validate each response.results using jsonschema in context.planet_jsonschema

```

**Note:**

In the course of writing these example tests, I found two defects in [The Star Wars API](https://swapi.dev/).  The tests which found the defects have been tagged with `@found-defect`.  If you would like to run only the tests which are expected to be passing, just tell `behave` to exclude tests with this tag:

``` bash
behave -t @karate-style -t ~@found-defect
```

### Continuous integration

`.github/workflows/tests.yml` runs on pushes to `master`, on pull requests and on demand:

- `test` runs the framework's own tests and the `@ui` scenarios. It needs no outside service beyond installing dependencies.
- `star-wars-api` runs the API scenarios against [swapi.dev](https://swapi.dev/), except those tagged `@found-defect`. It depends on a public service, so its failure does not fail the workflow; check its result separately.

## Background

Originally developed in 2019, this project stemmed from the author's experience in test automation with Ruby, particularly using Cucumber with SitePrism. With a preference for Gherkin syntax, the author sought to explore similar capabilities in Python. Behave was chosen due to its similarity to Cucumber. While no direct equivalent of SitePrism was found for Python, the author crafted a basic page object model after researching various approaches and articles.

## Features

- Automation of scenarios written in Gherkin syntax using Behave
- Simple page object model for organizing tests
- Utilizes Playwright for browser automation
- Supports [Karate](https://github.com/karatelabs/karate)-style syntax for API testing (early proof of concept)
- Includes two sample scenarios for testing a basic web form, [`index.html`](index.html), which is served locally while they run

## Getting Started

### Prerequisites

- Python 3.10 (or newer) installed
- Ensure that the `python` and `pip` commands are linked to Python 3
- If both Python 2 and Python 3 are installed, you _may_ need to use `python3` and `pip3` instead of `python` and `pip`
- Using macOS, Ubuntu Linux, or Windows

### Installation

1. Clone this repository.

   ``` bash
   git clone git@github.com:nathanchilton/behave-framework-demo.git
   cd behave-framework-demo
   ```

2. Create a Python virtual environment using venv:

    ```bash
    python -m venv venv
    ```

3. Activate the virtual environment:

    macOS/Linux:

    ```bash
    source venv/bin/activate
    ```

    Windows:

    ```bash
    venv\Scripts\activate
    ```

4. Ensure that `pip` is installed:

    ```bash
    python -m ensurepip --upgrade
    ```

5. Install the dependencies:

    ```bash
    pip install -r requirements.txt
    ```

6. Install the required browsers for Playwright:

    ```bash
    playwright install
    ```

### Running Tests

- To execute all the automated scenarios:

    ```bash
    behave
    ```

- To execute only tests which are expected to pass:

    ```bash
    behave -t ~@found-defect
    ```

- To execute just the UI tests (in `features/easy-addition-form.feature`):

    ```bash
    behave -t @ui
    ```

- To execute just the "Karate-style" tests:

    ``` bash
    behave -t @karate-style -t ~@found-defect
    ```

- Only `@ui` scenarios start a browser, and it runs headless (no window). To watch it:

    ```bash
    behave -t @ui -D headless=false
    ```

- To use another browser, set `browser` to `chromium` (the default), `firefox` or `webkit`, either in `behave.ini` or on the command line. (`chrome` also means Playwright's Chromium.)

    ```bash
    behave -t @ui -D browser=firefox
    ```

- To run the form scenarios against a deployed copy of the page instead of the local one:

    ```bash
    behave -t @ui -D form_url=https://www.nathanchilton.com/webform/addition_form.html
    ```

- To execute the tests of the framework itself:

    ```bash
    python -m unittest
    ```

- To execute tests in parallel:

    ```bash
    behavex -t @TAG --parallel-processes 4 --parallel-scheme scenario
    ```

    *(Replace `@TAG` with the specific tag or tags you want to include or exclude during parallel execution.)*
