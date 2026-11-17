#### \# Import/Export Microservice

#### CS361 Team 23 Assignment 7

#### 

#### \## 1. What this microservice does

#### 

#### This microservice converts data between two formats so a main program can work with spreadsheets:

#### 

#### \- Export: A JSON list of records becomes CSV text, with a header row and one row per record.

#### \- Import: CSV text with a header row becomes a JSON list with one record per row. The header names become the field names.

#### 

#### If the data cannot be converted, it returns a JSON error message, then keeps running.

#### 

#### \## 2. How to run

#### 

#### ```

#### pip install -r requirements.txt

#### python service.py

#### ```

#### 

#### The server listens at `http://127.0.0.1:5002`. Open a second terminal and run the test program: `python test\_client.py`. You can stop the server with Ctrl+C.

#### 

#### \## 3. Communication contract: Request data

#### 

#### Protocol: REST over HTTP. Base URL (local): `http://127.0.0.1:5002`

#### 

#### | Endpoint  | Method | Request body                                   |

#### | ---       | ---    | ---                                            |

#### | `/export` | POST   | JSON list of records (objects), sent as JSON   |

#### | `/import` | POST   | CSV text with a header row, sent as plain text |

#### 

#### Example calls (Python):

#### 

#### ```python

#### import requests

#### 

#### url = "http://127.0.0.1:5002"

#### 

#### json\_data = \[

#### &#x20;   {"name": "Ava", "age": "30", "city": "Portland"},

#### &#x20;   {"name": "Ben", "age": "25", "city": "Boise"},

#### ]

#### csv\_text = "name,age,city\\nAva,30,Portland\\nBen,25,Boise\\n"

#### 

#### export\_response = requests.post(url + "/export", json=json\_data)

#### import\_response = requests.post(url + "/import", data=csv\_text)

#### ```

#### 

#### \## 4. Communication contract: Receive data

#### 

#### The microservice sends the result back in the reply to the same request.

#### 

#### | Endpoint  | Success reply (HTTP 200) | Error reply (HTTP 400)   |

#### | ---       | ---                      | ---                      |

#### | `/export` | CSV text                 | JSON: `{"error": "..."}` |

#### | `/import` | JSON list of records     | JSON: `{"error": "..."}` |

#### 

#### Example calls (Python), using the responses from section 3:

#### 

#### ```python

#### csv\_text = export\_response.text      # "name,age,city\\nAva,30,Portland\\nBen,25,Boise\\n"

#### json\_data = import\_response.json()   # \[{"name": "Ava", "age": "30", "city": "Portland"}, ...]

#### ```

#### 

#### Check `response.status\_code`. If it is 400, read the message with `response.json()\["error"]`.

#### 

#### Notes:

#### 

#### \- An empty list sent to `/export` returns an empty CSV (HTTP 200, no error).

#### \- A CSV with a header row and no data rows sent to `/import` returns an empty list.

#### \- All values returned by `/import` are strings, because CSV has no data types.

#### \- Error cases (HTTP 400): the `/export` body is not valid JSON, is not a list, contains items that are not records, or has nested objects or lists as field values; the `/import` body is empty.

#### 

#### Example error reply:

#### 

#### ```json

#### {"error": "CSV data is empty. Send CSV text with a header row."}

#### ```

#### 

#### \## 5. UML sequence diagram: Requesting and receiving data

#### 

(uml\_sequence.png)

#### 





#### The test program calls the service with `requests.post()`. Flask routes the call to `export\_data()` or `import\_data()`, which use `records\_to\_csv()` or `csv\_to\_records()` and send back the reply.

