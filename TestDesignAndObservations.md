# Test Design for Restful API (https://restful-api.dev/)

Application Under Test - https://restful-api.dev/
Scope - API Testing
Deliverables: API Testing Automation Framework
Suggested Tech Stack: Python, package manger (pip), GitHub


## Design Phase 1 - Understand the API Documentation: 

Application: Restful API provides Rest API for testing purpose. 
Supported HTTP Methods: GET, POST, PUT, PATCH and DELETE


- **Exploratory Testing**
  - Used: Postman and API Documentation
  - **POST Add object**
    - Post API is accepting data with any schema and returning 200 Ok response and id name data in response
    - if name and data key sent in payload, displayed in response
    - **API Contract:** API accepts any schema, But displayed only name and data in response, if not sent NULL is set
    - The resources created with POST API are NOT get retrieved by Get call (**GET List of all objects**)
    - However using the id from POST API response, Return the created resource **(GET Single object**)
    - Extra '/' at end of API not striped, Considered as a different API endpoint and not throws error instead welcome message form Spring Boot
    - User able to create multiple objects with same data, no restriction on any other field for duplicate identification

  - **GET List of objects by ids**
    -  Returns multiple objects based on multiple id sent in query param
    -  If any object with id not exists, return remaining objects
    -  if None of objects with id exists, return empty array/list

  - **PUT Update object && PATCH Partially update object**
    -  PUT/PATCH API on default Objects, Returns error "reserved id and the data object of it cannot be overridden"
    -  On Custom/New created Object, PUT API updates the resource
    -  Name is set to NULL in PUT API if request body not contains key

  - **DELETE Delete object**
    - DELETE API on default Objects, Returns error "reserved id and the data object of it cannot be deleted"
    - On Custom/New created Object, DELETE API delete the resource

- **Observations**
  - On Default Objects PUT/PATCH/DELETE cannot be used as the object Ids are reserved.
  - POST API should have returned standard 201 Created status code. But returns 200 OK
  - POST API not idempotent means for each request,  API created a new Object wth same request
  - POST API with Empty request body still creates an object
  - No Authentication required, ContentType supported = application/json
  - 405 status code on PUT/PATCH/DELETE Actions on default objects

## Design Phase 2 - Create Test Cases
  - **EP001 - GET List of all objects**
    - TC001 - should list all default objects

  - **EP002 - GET List of objects by ids**
    - TC002 - should list all objects for given valid object IDs
    - TC003 - should list valid objects for given valid and invalid object IDs
    - TC004 - should return 404 no object found for for given all invalid object IDs
      - Note: Expected : 404, Actual is 200 OK with Empty []

  - **EP003 - GET Single object**
    - TC005 - should return the single object with valid default object ID
    - TC006 - should return 404 for the invalid object ID
      - Note: Error message has incorrect spelling for 'Object'
    - TC007 - should return the custom object created using POST API (dependent on TC008)

  - **EP003 - POST Add object**
    - TC008 - should able to create object with name and data fields and return 200 OK (related to TC007)
    - TC009 - should not allow to create object with same name,
    - TC010 - should not allow empty object creation
    - TC011 - should not allow object without name field
      - For TC009 - TC011: Note: Expected : 400 Bad request, Actual is 200 OK. Objects get created
  
 - **EP004 - PUT Update object**
    - TC012 - should able to update a custom object on fields name and data
    - TC013 - should not allow to update default object
    - TC014 - should not allow empty object update
      - Note: Expected : 400 Bad request, Actual is 200 OK. Objects get update
  
- **EP005 - PATCH Partially update object**
    - TC015 - should partially update a custom object with valid fields
    - TC016 - should not allow to partially update a default object
    - TC017 - should not allow empty patch update

- **EP006 - DELETE Delete object**
    - TC018 - should delete a custom object successfully
    - TC019 - should not allow deletion of a default object
    - TC020 - should return 404 when deleting a non-existent object


