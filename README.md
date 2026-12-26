# Ten AWS Projects

![Ten projects from a private share link to a help desk app](docs/cover.jpg)

Ten small projects, from sharing one file to a help desk with AI. **Try them all with no AWS account and no cost**: they run on a pretend AWS on your own computer. When you're ready, the same code runs on the real one.

| Before you start | |
| --- | --- |
| **Who it's for** | Beginners who want to learn AWS by building, without the fear of a bill |
| **Know first** | Simple Python, such as steps 1 to 4 of [Python for AI](https://github.com/chhavi-gg/python-for-ai-step-by-step) |
| **Why it matters** | Reading about AWS services is confusing. Building one small thing with each makes it clear what they are for |
| **At the end** | Ten working projects, and a clear idea of what each service does |
| **Time and cost** | 30 to 90 minutes each. Free on your computer. The real cloud may cost money |

## Start

You need [Python](https://www.python.org/downloads/) 3.10 or newer.

```bash
git clone https://github.com/chhavi-gg/ten-aws-projects.git
cd ten-aws-projects
python -m pip install -r requirements.txt
python try_projects.py 1
```

## Basic

### 1. Share a private file

![How it works](docs/1.jpg)

```bash
python try_projects.py 1
```

**You learn:** Files are private by default. Share a link that expires, not the bucket. [Read the code](01_share_link)

**On real AWS:** `python 01_share_link/app.py YOUR-BUCKET-NAME photo.jpg`

### 2. Notes that stay

![How it works](docs/2.jpg)

```bash
python try_projects.py 2
```

**You learn:** Choose your keys by the question you'll ask. Query reads one person's notes, not everyone's. [Read the code](02_notes)

**On real AWS:** `python 02_notes/app.py add "Book the hall"`

### 3. Your first API

![How it works](docs/3.jpg)

```bash
python try_projects.py 3
```

**You learn:** Code can run with no server. Check every input, and limit how often it can be called. [Read the code](03_first_api)

**On real AWS:** Deploy

## Middle

### 4. A website

![How it works](docs/4.jpg)

```bash
python try_projects.py 4
```

**You learn:** Keep the bucket private and let CloudFront serve it, quickly and over HTTPS. [Read the code](04_website)

**On real AWS:** Deploy, then `python 04_website/upload.py YOUR-BUCKET-NAME`

### 5. Label photos by themselves

![How it works](docs/5.jpg)

```bash
python try_projects.py 5
```

**You learn:** One service can wake another. Nobody has to press a button. [Read the code](05_photo_labels)

**On real AWS:** Deploy, then upload a photo to the bucket

### 6. An order queue

![How it works](docs/6.jpg)

```bash
python try_projects.py 6
```

**You learn:** One bad order shouldn't stop the rest, and one order sent twice should count once. [Read the code](06_order_queue)

**On real AWS:** Deploy, then send a message from the SQS page

### 7. A daily reminder

![How it works](docs/7.jpg)

```bash
python try_projects.py 7
```

**You learn:** Run code on a schedule, in your own time zone. [Read the code](07_daily_reminder)

**On real AWS:** Deploy, then add a row with `day` and `task`

## Advanced

### 8. Summarise with AI

![How it works](docs/8.jpg)

```bash
python try_projects.py 8
```

**You learn:** Call an AI model on AWS, limit the length, and read the token count. [Read the code](08_summary)

**On real AWS:** `python 08_summary/app.py notes.txt`

### 9. An agent that asks first

![How it works](docs/9.jpg)

```bash
python try_projects.py 9
```

**You learn:** The model suggests. Your code checks stock, and you say yes before it orders. [Read the code](09_agent)

**On real AWS:** `python 09_agent/app.py`

### 10. A help desk

![How it works](docs/10.jpg)

```bash
python try_projects.py 10
```

**You learn:** Everything together: a page, an API, AI, a daily limit and an alarm. [Read the code](10_help_desk)

**On real AWS:** Deploy, then open the address it prints

## Use the real AWS

1. **Set a [budget alert](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) first.** It warns you, but it doesn't stop the spending.
2. Install the [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) and [sign in](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-authentication.html).
3. Where it says **Deploy**, install the [SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html), open that project's folder and run:

```bash
sam build
sam deploy --guided
```

`sam build` needs Python 3.13. If you have another version, use `sam build --use-container`, which needs Docker. Projects 3 and 10 ask whether it's fine that anyone can call them. Answer yes, or they won't be created.

**Delete it when you're done**, or it may keep costing money: empty any bucket, then run `sam delete` in the same folder. Projects 1 and 2 make a bucket and a table called `ten-aws-notes`. Delete those on the AWS website.

## Good to know

- The pretend AWS is [Moto](https://docs.getmoto.org). It behaves like AWS for these projects but doesn't check permissions, and its photo labels are always the same.
- In projects 8 to 10 the AI replies are written examples until you use the real AWS.
- The code and templates pass their checks, but haven't been deployed to a live account yet. If a step fails for you, please open an issue.
- AI models use Amazon Nova 2 Lite. Set `MODEL` for another one from the [model list](https://docs.aws.amazon.com/bedrock/latest/userguide/models-supported.html). For project 10, change the permission in its template too.

## Three ideas to try

- **Easy:** Change project 1 so that the link lasts only five minutes.
- **Medium:** Make project 5 label photos of one subject you like, and list what it gets wrong.
- **Harder:** Join projects 3, 6 and 7 into one small shop, draw it, and write down what it would cost.

## Where this is used at work

Private files, order queues and small APIs are everyday parts of a cloud engineer's or backend developer's work.

## Next step

Put one of them online with [the cloud path](https://github.com/chhavi-gg/cloud-learning-path). Working with another cloud later? Look up the names in the [Cloud Service Finder](https://chhavi-gg.github.io/cloud-service-finder/). For an exam, see [Cloud AI Certifications](https://github.com/chhavi-gg/cloud-ai-certifications).

## Check your changes

```bash
python -m unittest
```

Next: [Ten Gemini Projects](https://github.com/chhavi-gg/ten-gemini-projects) · [Cloud Learning Path](https://github.com/chhavi-gg/cloud-learning-path) · [MIT licence](LICENSE)
