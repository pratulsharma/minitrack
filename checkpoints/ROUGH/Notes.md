const closu = () =>{
    let count = 0
    return function test(){
        return count++
    }
}

const check = closu()
const check1 = closu()

console.log(check())
console.log(check())
console.log(check())
console.log(check())

// promises 

// Promise --> represent result or error available later 
// promise represents results or error available later 
// await --> its call the async function or promise -> it pauses until the promise settles 
// await is used to call a promise and pause until it settles -> it does not stop execution 
// closures --> it retains the variable value and passes on to the callback function 
// stream --> http request bodies or payload arrive in chunks --> these are called streams 


// postgress DB install 
// run the db -> start postgresql@17
// createdb minitrack --> this creates the database

//Now we create the table schema in the database --> 
// CREATE TABLE if NOT exists tasks (
// ID  -- BIGINT (64 bit integer) GENERATED ALWAYS AS IDENTITY PRIMARY KEY
// TITLE -- TEXT NOT NULL CHECK (char_length(title) BETWEEN 1 and 200)
// DONE BOOLEAN NOT NULL DEFAULT false
// created_at -- TIMESTAMPTZ NOT NULL DEFAULT now())

// Here is the final schema 
```
-- Re-runnable Week 1 schema. Do not DROP the table each time you run this.
CREATE TABLE IF NOT EXISTS tasks (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  title TEXT NOT NULL CHECK (char_length(title) BETWEEN 1 AND 200),
  done BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- A small starter set, only inserted if the table is still empty.
INSERT INTO tasks (title, done)
SELECT 'Learn the JavaScript event loop', TRUE
WHERE NOT EXISTS (SELECT 1 FROM tasks);
INSERT INTO tasks (title, done)
SELECT 'Build a full-stack task tracker', FALSE
WHERE (SELECT COUNT(*) FROM tasks) = 1;

```
-- in summary create table IF NOT EXISTS tasks (
// ID TYPE, -> int, string, date, condition default value etc)
// insert the dummy data in the table --> why ?  so as to seed the table 

// INSERT INTO tasks (title,done)
// SELECT 'learn js' TRUE
// WHERE NOT EXISTS (SELECT 1 FROM TASKS) --> this checks if 1 rows already existed --> whether the table was empty or not

// Now we will create a db driver 
// what does the db driver do? --> it creates the pool in the connection 
// keeping a small number of reusable connections is cheaper that creating new 
// connection every time
// what does the pool do? --> one http connection to the db can support multiple db tranactions -->
// for example say if have pool of 5 --> 5 parallel interactions can happen with the db 
// how we come up with the pool size? --> later --> depends upon the traffic I think?
-- we will create this db driver in the frontend/lib/db.ts 
>[!WARNING]  
 > we use this in the db driver so that -  In Next.js development, hot reloading can reload modules, causing Option 2 to create additional pools. Your original globalThis version helps avoid that problem.
 > const globalForPg = globalThis as typeof globalThis & { taskPool?: Pool };
- Now we will create a functions that we are going to use in the BE calls for DB interactions 
- listtask and create tasks --> so obviously we need task object 
- since we need task object we need to define the type of the task object 
- we will read and write in this function 
- learn about using the pool for query 
- import the getPool function that returned the pool we created
- we use getPool.query<TaskRow>(`SELECT ..) --> to query the DB 
- to insert/write data in the DB 
> `INSERT INTO tasks (title) VALUES ($1) RETURNING id, title, done, created_at`,[title]
- Note that if we define the type of an object say 
> type Person = {
    fname: string;
    lname: string
} 
and then we want to use the array of this object then 
we use Person[]
[Open frontend/lib/tasks.ts](../../frontend/lib/tasks.ts)
- Ok we learned how to read and write into the postgres DB 
- Note that PG returns the id as a string even though we defined it as a bigint in the schema 
- Now what are we going to do? 
- validate the input request --> whether the incoming json is correct
- if the object is correct
- if yes then create the record in the db; if not send back the error 
- we will do all this in the route handler
- note that all the functions (GET, PUT, POST etc) in route handler are async 
- always use try/catch inside the async function
- note that the GET --> we respond with the headers with Cache-Control; can we send this hearsd with the POST? may be
- also create a route for the healthcheck 
- SQL Interview drill - find all the done tasks 
> SELECT id, title, done, created_at from tasks WHERE done = true ORDER BY id;
- updating the SQL table  use SET 
> UPDATE tasks SET done = true WHERE id = 1 RETURNING *;
- count the items 
> SELECT COUNT(*) FROM tasks WHERE done = false 
###### Q1. Why use $###### Q1. Why use $1 parameters instead of building SQL with template strings?
- so that sql query is separate from the data --> to avoid sql injection
- so that sql query cannot be used as executable as is 
![alt text](image.png)
- 
###### Q2. Why use postgres RETURING clause? 
- so that user know what data/row is updated, deleted or inserted on the same round trip
###### Q3. Is a generated database ID guaranteed to be gap-free?
- no, only uniqueness is guaranteed; 
- don't use ids for receipts etc.. because hacker would find out the sequence. 
- Senior follow-up: IDs should not be used as business-visible sequence numbers such as invoice numbers when the business requires a special gap policy. That requirement needs separate domain logic and careful concurrency design.
###### Q4.What happens when the database connection pool is full?
- waits in the pool queue
- timeout if nothing is available in a given timeout 
- Example: With a pool limit of 10, the first 10 long-running
queries can use connections while the 11th request waits. If requests arrive faster than queries finish, latency and queue length grow.
- Senior follow-up: Production configuration should coordinate application-instance count, pool size, PostgreSQL's connection limit, query timeouts, and pool wait timeouts. Scaling to 20 app instances with a pool of 20 could potentially request 400 database connections.
###### Q5 What should happen if PostgreSQL becomes unavailable?
- code should catch it 
> try {
  const tasks = await listTasks();
  return Response.json(tasks);
} catch (error) {
  console.error('Unable to list tasks', error);
  return Response.json(
    { error: 'Service temporarily unavailable' },
    { status: 503 },
  );
}
- 
> Senior follow-up: Retries are safest for transient failures and idempotent operations. Blindly retrying an INSERT after an uncertain network failure can create duplicates, so creation APIs may need an idempotency key or another deduplication strategy.

- now we will start the FE with create-next-app rather than completed code 
- here we start with deleting the existing main page.tsx code 
>11/15/26
- So we will write a server side code that will directly invoke the db get the output 
- and display as a list of tasks ; a new thing we will use us suspence -> we use it for 
- providing the loading...
- a new thing I am learning here is that when this server based page is invoking and DB its not storing the output in a state; its storing it in JS variable and mapping it through to display the list of tasks 
- since we are starting from scratch again I need to setup the BE again -- so what all was in the backend 
- tasks.ts --> functions that was interacting with the DB listTasks and writeTask function 
- route handles in api/tasks (so that when we .. checj why the path for the api matters) that will handle the api calls; this route handler would intern call the listTasks and writeTasks functions from tasks.ts file and handle GET and POST requests. 
- we also need a validation --> of the title --> is it string? if yes then trim the end
- we also need a dababase driver function (in db.ts) -> this is for creating pools and then querying the DB using this driver
- we also need DB schema and the type for the tasks object/row 
- now lets work on the FE 
- first write a server page that will directly invoke the listTask and display the list of tasks 
- we will create a TaskList function that will 1) invoke the listTasks function -> assign it to some variable and then display the list --> 

>11/16/26
- handling a map in react to display the list 
  - generally use li and inside that use a key -> something unique 
  - use span to display the items inside it 
  - ARIA means Accessible Rich Internet Applications.
  - ARIA attributes help assistive technologies, such as screen readers, understand an interface
  - so some stuff learned along the way --> we can use suspense with fallback 
  >     <Suspense fallback={<p>Loading tasks...</p>}> <TaskList /> </Suspense>
  - we also learn that we can use conditionals in the class, also use line through based on the condition
  >     <span className={r.done ? "text-slate-300 textline-through" : "" }>{r.title}</span>
  - also checkbox
  >      <span aria-hidden="true">{r.done ? '✅' : '⬜'}</span>

 #### Interview questions: 

 - what is the difference between server and client components?
   - the server component can directly access the server side resources like postgres db, it does not send the js to browser.
   - client component is needed when we need interactive pages -> forms etc - forms etc, when we need useState etc. 
 - what is hydration?
    - a page is rendered by server side, then on top of it a clint side page updates it. 
    - Common problem: A hydration mismatch occurs when the client initially renders different content from the server, for example by rendering Date.now() or a browser-only value during the first render without handling the difference.
- why not use initial tasks using useEffect?
    - so that the first page load uses server side component, it also saves the extra trip to backend. 
- Why must secrets stay out of browser code?
    - browser code can be instected by the user. Secrets need to be hidden.
-  What is a React list key, and why should it be stable?
Interview-ready answer: A key identifies an item among its siblings so React can match that item between renders. A stable database ID helps React preserve the correct component state and update only the items that were inserted, removed, or reordered.

> tasks.map(task => <li key={task.id}>{task.title}</li>)
- Using the array index can cause state to follow the wrong visible item after a deletion or reorder. If the first item is removed, every later index changes even though those task identities did not.

- Important nuance: key is used internally by React and is not passed to the component as a normal prop. Pass task.id separately if the child component needs the ID.

> day-05
- Now we will add PATCH (update) and DELETE to the route handle
- PATCH is update ; note that for the update/patch we need primary key (id)
- so the pattern is 'Update <tablename> SET <attributename> = $1 WHERE <primarykey> = $2 RETURNING id, title,done,created_at',[attributename,primarykey]
- so first we will use the function - tasks.ts (thats the one in the /lib) and then call it in the route handler
- for deleting we use 'DELETE FROM tasks WHERE id=$1 RETURNING id', [id]
- now we will update the route handler in /api/tasks/[id]/route.ts --> note that its inside [id] directory
- one important thing to note is that when we are updating/patching or deleting a record/task we need to send the id in th path; so we need to capture the if from the path in route handler
- we get it from the RouteContext -> Note that we need to define the type of RouteContext 
> type RouteContext = { params: Promise<{id: string}> }

- for route handler i noticed that all awaits are inside try/catch --> may be due to different type of failures need different type of error response. 
- Note that in delete route handler we want to use {id} in the catch block so de define it before (or outside the try block)
- Now we want to work on the form --> a real client side page in which the user will add a new task and add it in the db

- 
- what is the update pattern --> we need primary key so that we know which row to update?
- we also need to know which attribute to update --> for that we use set blah blah
- Update tablename set fname $1 where primarykey $2 Returning id,
- what do need in the delete? we also need primary key in the delete --> 
- note that for the delete and update we need id; the path will have the id ../tasks/id/
- the FE we create the dir structure --> tasks/[id]/route.ts 
- type RouteContext = {params: Promise<id: string>}

>> 11/24/2026

- controlled input --> where the form input value is a state --> defined by the user input can be changed by onChange; 
- post validation --> possibly the validation of the user input 
- persistance --> db 
- failure boundary --> defined in the validation 
- onChange changes the used input --
- onsubmit submits the form object 
- preventDefault prevents the form reload 
 >> 11/26/2026
 I have 3 hrs 30 mins --> lets do a 3 hrs marathon 
- creating POST function for route.ts 
- it takes the query input and provides the response - a promise because its a async function 
- it parses the input; validates the body and then get whatever is needed from the body and then sends 
-  a response back; 
- The Request and Response are standard web API types -> Request has headers, body, url and more. Response is what goes back 
- I will focus on add-task component - a fe component; what does this component do? --> 
  - this component has a form that allows user to add the task; post the task and add it in the backend db -> postgres db 
  - for this kind of FE component that has form we typicaly use - states for 
    - saving the form input
    - displaying error 
    - loading/busy
    - for the post we can also refresh the server side data. 
    - So how I am going to approach this --> 
    - 1) define 'use client'; import all that is needed -> types, libs, functions 
    - 2) define the function and its arguments and type of the arguments 
    - 3) define the states needed 
    - 4) define the form - inputs - onChange ; button 
    - 5) define the error block 
    - 6) define the list block that displays the list of tasks
  - I have decided to use the the old way of fetching the tasks - when the page loads, useEffect runs and then calls the get API to fetch the data 
 

 - Brain dump -> start with writing the input 

 >> 11/27/2026

 - today I am planning to do day 5 and day 6 before I go. The goal is to master the chapters 
 - the first thing I learned is that inside useEffect we cannot call the async function directly; we have to create the async function inside the useEffect
 - and then call it;
 - This is what we did today for the day-01 -
 - added the addTask, deleteTask, updateTask and (get -> in useEffect) when we add a new task; at the end of addTask we will refresh
 - the useEffect by setReload key++ --> this is a dependency for the useEffect -whenever the setLoadKey changes, useEffect reruns and gets
 - the new list; we could have also updated the POST returning the whole list again or the added item again; in the FE we could have added 
 - that to the current list and displayed it --> but if we are doing some kind of filtering or data massaging its better to get the
 -  new list again from the BE 
 - for the table we are using grid system  
 

 >> 11/28/2026
 - make the patch, done and delete work 
 - Mostly worked on the code --> update and delete works.
 - The problem was in the payload I was sending from the frontend 

 >> 11/29/2026

 - today I will work on the updating the title/task 
 - for update I need to send the ID and the attribute to update and its value
 - I need to know when clicking on the update how the form opens -> idealy it should contain
 - the older value 


 >> 11/30/2026
 - I plan to finish the edit functionality today. 
 - Edit functionality is important as its needed in all the forms
 - We will use inline edit. What it means is that the edit button will be available when the page loads. Clicking on the edit button will allow us to edit the input of the form also two other buttons would be visible when we have this edit view 
    - save and cancel 
- so what all we need to to make this happen -> when we click on the edit button --> handleEdit -> handleEdit will set the editId to that row. 
- the title span will be displayed based on the condition -> if the editId = task.id then display the edit form 
- else show the regular title 


>> 12/01/2026 
> every time the state changes to a different value in react component --> it re-renders, if the state changes to the same value -> it won't re-render
- so the typical pattern we use for the focusing mouse onto the form input --> say we click on the edit button-> this will change the editId state --> we will use this to call a useeffect [editId] - inside the useeffect we will change the ref.current.focus() and ref.current.select() --> these will focus the mouse inside the input element and select the existing text inside the input.

### React refs: focusing the edit input
 
- `useRef` gives us a container with a `.current` property. It keeps the same
  container between renders.
- For a DOM ref, React puts the actual browser element in `.current` when the
  element appears. When React removes the element, `.current` becomes `null`.
- Changing `.current` does **not** cause a re-render. Use state for values that
  should change what React displays.

Example: click Edit to show an input, focus it, and select its text:

```tsx
import { useEffect, useRef, useState } from 'react';

function EditExample() {
  const [editing, setEditing] = useState(false);
  const [title, setTitle] = useState('Buy milk');
  // This ref can hold a browser input element, or null.
  const editInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (editing) {
      editInputRef.current?.focus();  // Put the cursor in the input.
      editInputRef.current?.select(); // Highlight the existing text.
    }
  }, [editing]);

  return editing ? (
    <input
      ref={editInputRef}
      value={title}
      onChange={event => setTitle(event.target.value)}
    />
  ) : (
    <button type="button" onClick={() => setEditing(true)}>
      Edit {title}
    </button>
  );
}
```

**Sequence:**

1. Click Edit; `setEditing(true)` changes state.
2. React re-renders and puts the input on the page.
3. Because the input has `ref={editInputRef}`, React sets
   `editInputRef.current` to that input element.
4. The effect runs after the update and calls `focus()` and `select()`.

The `?.` means "call the method only if `current` is not null." In MiniTrack,
`editId` plays the role of `editing`: changing it shows the selected task's
edit input and triggers the effect. Calling `focus()` immediately after the
state setter can be too early because the input may not exist yet.

Other DOM element types: `useRef<HTMLDivElement>(null)` for a `<div>` and
`useRef<HTMLButtonElement>(null)` for a `<button>`.


- Ok so here are my notes for useRef --> its kind of a pointer to some html element; it could be a variable (similar to state but does not re-render the page). Now when we have attached it to some html element -> say input ; now say we want to focus the mouse on the input when we click on the edit --> how will we do it --> our goal should be to change the ref.current.focus() --> now this can be done by changing some state --> that state triggering useeffect --> that setting ref.current.focus()

- so here are the steps --> first we define the ref 
> const editInputRef = useRef<HTMLInputElement>(null)
- attach it to the html element -> in our case we will attach it to the input element
>>  <input placeholder="" className="bg-slate-300 rounded p-2 text-gray-800"
>>                        ref={editInputRef}

- with handleEdit (the button associated with this input) -> we will update editId state 
>> const handleEdit = (id: Task['id'], title) => {
>>    setEditId(id)
>>    setUpdateTitle(title) 
>>           }

- this change in the editId would trigget useEffect --> 
useEffect(() => {
  if (editId) {
    editInputRef.current?.focus();
    editInputRef.current?.select();
  }
}, [editId]);

- this will set the   
    editInputRef.current?.focus();
    editInputRef.current?.select();
- above these would focus and select the text for the input 

- now let us also look at how will we show the error? 
- first of all we need to collect the error --> the error can occur while calling the backend api;
- error can occur while parsing the response etc. When error occurs we setError and it rerenders the page 
- In the page we have {error? (return error page): (return regular stuff) }
- Ok now lets add the filter --> what will the filter do? 
- Note that we have "done" attribute -> true or false. We want a dropdown filter that can show done, not done and all the tasks,
- For that we can use <select html element for dropdown; define a new state called filter; filter 
- Define a derived variable from tasks called filteredTasks -> if filter==='open' then only show done=open tasks etc. 
- map the list based on the filtered tasks
- make sure to define the filter types = all | open | done 
- thing to remember how the select dropdwon works  - 
>>       <select value={filter} onChange={event =>setFilter(event.target.value)}>
>>          <option value="all">All</option>
>>          <option value="open">Open</option>
>>          <option value="done">Done</option>
>>       </select>

- Looks like I forgot everything about the route.ts 
- Lets look at the DELETE function for easyness ---> first lets look at what all this route handler is suppose to do?
- At a high level it is suppose to get the payload (body, headers, tokens, path params); validate the payload; apply logic -> read, write or delete from the db and then create a response and send back the response. 
- So we I need to learn these things tomorrow (day-03) - do 2 sittings 

Sitting 1 
  1) how to get the palyload from the body 
  2) from the path 
  3) routecontext
  4) what to validate 
  5) how to read/write/delete from the DB 
  6) how to create a response
  
Sitting 2
  1) URL shortner

>> 12/2/2026

- how to get the payload from the URL
- define the routecontext type -
- get the params from the routecontext 
- so how exactly the routecontext work? -> it looks at the directory path and based on that it grabs the params - for example if the path is /api/tasks/[id]/route.ts then
- we can get the id from the routecontext --> { params: Promise<id:string> }; now since its a promise we need to await to get the value out of the routecontext 
- Before we proceed lets learn object destructuring in JS 
```tsx
const user = {name: "p": lname: "s"}
const {name, lname} = user
 or 
 const name = user.name
 const lname = user.lname
 ```
 - coming back to url params --> define the type for the routecontext 
 - type rourecontext = {params: Promise<id:string>}
 - const test = await params
 -  const id = test.id 
 >> or const {id} = await params
 - the body will come from the request --> request is also a promise its of type Request 
 - so in the route say for PATCH we will have 2 arguments - (request: Request, {params}: routecontext): Promise<Response>
 - So here will be a typical pattern of the route handler 
 - Get the is from the params -> you get it from the routecontext; validate the id
 - get the body from the Request; validate the body
 - if the id or the body are not good then send a response back --> 
 >> return Response.json({error:'id incorrect'}, {status:400})
 - lets take a break and learn about the JS object literal and JSON
 - JS object literal - 
 >> { error: 'error number1' }
 - JSON -
 >> {"error": "error number1" } // all text 
 - converting between the object literal and json
 > const convertedToJson = JSON.stringify({error: 'error number1'})
 > const convertedToObject = JSON.parse({"error": "error number1"})
- coming back to the response, when we return (Response.json is a standard web api response)
> Response.json({error:'error number 1'}, {status:400}) --> the client receives
> HTTP/1.1 400 Bad Request
> Content-Type: application/json
> {"error":"error number1"} // so the client/frontend receives the JSON
- ok now we have covered the response when validation fails; when validation does not fail we call the patch function --> say for title update or done; then we send back the response;
- so now lets look at the patch function - 
 `UPDATE tasks SET title=$1, done=$2 WHERE id=$3 RETURNING title, id, done`,[title,done,id] <- these are variables defined somewhere



- Ok, I think enough of FE; lets work on URL shortner 
- url shortner is used as links in chat responses, arcticles etc.
- so at a high level the system should take a long URL as a payload; create a short url, save it and send back the response; 
- when user clicks on the short URL, the long URL along with 301 or 302 is sent back as a response. This re-directs the user to the long url page
- Ok now lets start with the document -->
- Ok, I will start with the resuirements 
>> Functional requirements
- Can anyone create the SURL? or user needs to login?
- Do they need to have a TTL? is custom alias needed?
- Are we going to collect the click analytics or the analytics need to be real time?
- Should the link re-direct permanently or the destination may change. 
- What should happen to expired, invalid or disabled links?

>> Actions
- user submits the long url and receives a short URL
- user clicks on the surl and is re-directed to lurl
- there is no TTL
- custom alias and analytics are optional extentions.
- redirect should be fast and highly available. Creating surl can take time. 

>> Now lets look at the non functional requirements - scaling - we do this to identify the bottlenecks 
>> we can refine these numbers later based on our dicsussion
- users/month ?, requests/month? payload size? DB requirements? storage requirements?
- Assuming 100 million new links per month 
- Redirect/or read happens 100 times more than the link creating R:W is 100:1 ratio
- the record along with indexs and metadata is about 1KB
- the service should be highly avilable even if the one part of the service breaks down

>> Based on above lets do some estimations -
- 100 mi links / month -> 100/30 -> 3.3 m new links per day 
- with 100:1 R:W ratio --> 3.3x100 -> 330 m read requests per day 
- with 1KB storage for each link 1KB x 100 M => 100GB **storage requirement** per month ++. <span style="color:red">This is before replication and backup</span>

## - Now lets look at the API

 - <mark>POST API for sending the LUR </mark>
 -  method: POST 
    url: /myapp/createsurl
    body: JSON.stringify({lurl: "lurl", customm_alias: null, expires_at:null})
 - Response:
   {"surl":"http://app.ly/abcd", "expires_at": null}
- Redirect :  GET /{code} or GET /abcd 
- Inside our db we will have {code: abcd, lur; ".....longurl...."}
- the response of GET will be 301 found, location: ..longurl.. and browser will go to that 
- with 301 the long url is permanent and ca be cached for a long time next time the browser may not even call our service
- with 302, the lurl is temporary, could be cached for short time
- I would use 302 for now
- Now we need to use a strategy to create a short code for the lurl
- For uniqueness and covering large number of links we can use base 62 (a-z, A-A, 0-9) - with base 62 7 charaters can 
- represent 3.5 T unique links 
- Ok we will start with generating unique number (we can use postgress, or blocks of numbers per server in distributed system). Then convert that number to base62 and save it as a code - abcd456 --> the short url code 
- Now once we have a unique number why do we convert it to base62? --> because we will have millions of requests per month and very soon we would have covered billions of numbers so the length would be too long -> a billion has 10 digits 
- hence base62 would give us a shorter number 
- what would be the schema? --> 
>> code  as primary key
>> longurl:
>> created_at:
>> user: -> who created it
#### - how would this work?
write path<span style="color: red;">****</span>
 1) user sends a lurl
 2) the service converts it to surl (a code)
 3) saves it in the db and sends back success
 
 read path <span style="color: red;">****</span>
 1) user clicks on the surl; the code is sent to the service 
 2) the service looks up the db and retrives the lurl with the redirect code
 3) the browser gets the lurl and redirect code and goes to the lurl page 

- the above is a very simplistic explanation --> we are using same paths for read and write; now since the read is 100 times higher than write we can have separate paths for those. 


#### 3/12/2026
- finish the backend coding 
- finish the url shortner
- do the RAG half way 
- one DSA
- review 

- Start with the RAG - retrive augment generate 
- Questions to ask 
 - Are the doc public, private, web pages 
 - Whats the latency requrement, cost targets and service availability
 - How fast the latest documents uploaded should be available for search
 - Does it have a single QA capability or does it need to support context from the previous conversation.
 - Should the answers be from the retrived documents or can it add answer from general model.
 - Should the answer include citation?

 I thinks thats good for now for the RAG stuff, get back to the URL shortner 
 - The basic design would have one Application server that would do both the SURL generation saving it to DB -> WRITE and decoding the SURL and responding with the LURL (READ)
 - But given 100:1 R:W ratio its better to separate the tasks; so we will have seperate service to generate the surl and another one to retrive/read -> to start with we can have common database 
 - We can also have a cache between the DB and the retrival service. 
 - To support the analytics we can also have a change pipeline/analytics queue that will feed the analytics workers, analytics workers can store the analytics data into some datalake/or verical db like redshift for query and generating reports 
 - For scaling we can have multiple application servers fronted by a load balancer for write, sililarly we can have load balancer for the read/redirect service, we can have distributed cache

#### 12/12/2026

##### Min target 
- 2 2 pointer problems 
- URL shortner for 40 mins 
- FE for 40 mins 
##### Max target 
- 2 2 pointer problems 
- URL shortner for 40 mins 
- FE for 40 mins 

--- make notes for this today ------
- coming back to the FE app after a long time 
- lets review the route.ts file 
- this file would server the FE request 
    - for GET request --> it get the params --> extract whatever is needed from the param --> validates it ; calls the function that deals with the DB ; creates the response and sends it back; for the GET function we have "params" as an argument;
    and Promise as a response. 
    - Here's an example --> 

    - for GET request we don't need any argument in the function
    async function GET():Promise< Response> // note that for GET we do not have 
     try{

     } catch (err) {

     }

    type RouteContext = { params: Promise<{id: string}> } // this means that params.is is not valid - {id} = await params is valid because params is async 
  - lets finish the primer on ts 
  - in js let title = "something"
              title = 24 would work but in TS it won't work as the lint and ts compiler will give error 

          in TS -> let title:string = "something"
                    title = 24 ->// error 

  - how to we check typescript code ; npm run lint && npm run typecheck 
  - npm run lint 
  - npm run typecheck 
  - where do we define the task:
    - when we define a variable let title:string = "something"
      - function argument - function(title:string){

      } 
      - function return --> async function(title:string): Promise<response>           

  > subarrays with k different integers
 - 

#### 12/14/2026
- Looks like I did not remember anything in react
- Looks like I need more focus and build the project from scratch myself and learn on the go; review it naext day again
- lets start with a simple todo list
- Spec of the Frontend 
  - The page need to have a background color of dark blue 
  - Title: Your last Todo tracker 
  - input form : button (add)
  - filter - all, done, open 
  - list of todos : done(toggle), edit, delete 

  - adding the todo in the form will add the todo in the list below 
  - clicking on done will create a strickthrough line 
  - edit will be inline
  - delete will delete the todo 
  - the backend will be added later on 


Steps# create next js app
 - Lets plan the main page 
  - Everything is centered --> flex distributes the items horizontally
  - Lets do the logic first - 
    1) h1 -> Your last Todo tracker, 
    2) <label> <input value={todoTitle} placeholder="" onChange={()=>setTitle type=""} ---> 
    3) const [todoTitle, setTodoTitle] = useState<string>("")
    4) after adding the input I need to submit the new todo -> use button with type = submit; put everything inside a form with onSubmit 
    5) create an onSubmit function -> this function should call the API to save it to the DB ; for now we will use an array
    6) for the list we will use a map over the task array 
    7) let do this much first 
