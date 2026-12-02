# Agent Architecture: Model and Harness

*Uncle Jack's Agent Notes · Updated 2026-11-29 · About 6 minutes*

<!-- lesson-layer: plain -->

## The chat is only the part we can see

I ask a travel assistant: “Plan four days in Okinawa for my family.” The chat
window is familiar. What happens behind it is easier to miss: one part reads
the request, another may look up current travel information, and the answer
has to get back to the screen.

This kind of travel service is real. Google Cloud's case study describes
SabreMosaic Concierge IQ as a conversation-based service for planning, booking,
and managing trips. It says the service uses Gemini models, Google Maps
Platform, and SabreMosaic APIs, and that Virgin Australia adopted it first.
The company has not published the full internal design, so I am using the
example to make the jobs concrete—not claiming to know how its private system
is wired.
[Google Cloud's Sabre case study](https://cloud.google.com/customers/sabre)

Here are the separate jobs in a typical setup. The **chat** is where the
traveler asks and sees the result. The **model** makes sense of the request and
can suggest what information it needs. The **harness** is the software that
handles the model's exchanges with available tools: it sends the request to
the model, routes a search request to a connected service, and brings the
result back. A travel service, such as a flight or map provider, supplies the
actual information.

The word **harness** is used differently across the industry. In this note, I
use it for the part that coordinates the model's interaction with tools. It
does not mean the chat screen or the travel service itself. Some products keep
these jobs in separate services; others combine them behind one product.

```mermaid
flowchart TB
    %% visual-id: travel-agent-system-map
    accTitle: The parts behind a travel-planning chat
    accDescr: A traveler enters a request in a travel chat. The chat passes the task to a harness, which coordinates exchanges with a language model and connected travel tools or services. The model can answer or request information; travel services return current information through the harness. The harness returns the assembled plan to the chat, which shows it to the traveler. A product may place software between the chat and harness. This simplified map does not describe the private architecture of SabreMosaic or another named product.
    traveler([Traveler: asks for a trip plan]) --> chat[Travel chat: request and itinerary]
    chat -->|Trip request| harness[Harness: model and tool exchanges]
    harness -->|Request with context| model[(Language model)]
    model -->|Answer or information request| harness
    harness <-->|Search request and current information| services[Travel services: flights, maps, bookings]
    harness -->|Plan and options| chat
    chat -->|Shows the result| traveler
```

Read from top to bottom. The traveler sees a chat; the model and harness do
different work behind it, and connected services provide information that the
model cannot look up on its own. The drawing is intentionally simple. Some
products have another software service between the chat and harness, and some
combine those responsibilities.

If I only want a few ideas for where to go, a model may be enough. When I need
current fares, schedules, or a booking, the product needs a way to reach the
travel services that hold that information.

That difference matters when an answer sounds certain. A model can write a
plausible itinerary without checking whether flights still have seats. A
connected service can provide current information, but prices and availability
can change before a person books. The chat may look like one product, but what
it can actually do depends on which services its surrounding software can
reach.

The point I keep is: **the model interprets; the harness connects that work to
tools; the chat is how the person gives the task and sees the result.**

<!-- lesson-layer: advanced -->

## One documented way to split the work

“Harness” is a useful technical name, but it does not mark the same software
boundary in every product. Anthropic describes a harness as the loop that
calls the model and routes its tool requests. Cloudflare's current Agents
documentation also describes a harness as coordinating model calls, tool
execution, and returned results. These are provider definitions, not a rule
that every product uses the same architecture.
[Anthropic's managed-agent design](https://www.anthropic.com/research/managed-agents)
[Cloudflare's harness documentation](https://developers.cloudflare.com/agents/concepts/harness/)

OpenAI's Agents API documents one especially clear separation:

- **The harness** coordinates the model and tool exchanges and maintains the
  session in OpenAI's managed setup.
- **The application server** connects the Agent to the product. It sends work,
  receives progress and results, and handles function tools that the
  application provides.
- **Tools and services** let the model request work outside its own response.
  A tool is the callable capability; a travel or map service is the system
  that supplies information or performs the work behind it.
- **The execution environment** is an optional place to run commands or work
  with files. A task that uses connected services may not need one.

This is OpenAI's managed API design, not a diagram of SabreMosaic. It also
shows why saying “the harness is everything around the model” is too broad:
the product screen and application server can be separate responsibilities.
In a real product, one service may perform several jobs, so follow the
documented responsibilities instead of guessing from the product's chat
window.
[OpenAI's Agents API architecture](https://developers.openai.com/api/docs/guides/agents-api/architecture)

The travel example also shows why a harness and a computer-like workspace are
not the same thing. A product may need to look up a route or fare without
running code or opening files. Other tasks need an execution environment; many
do not. The architecture should provide the capabilities the task needs
without treating every Agent as if it were a coding tool.

Chapter 5 follows one request to a model and its response. Chapter 6 shows how the exchange can repeat. For now,
the boundary is enough: **the harness manages the model's interaction with
tools, while the product handles how a person starts and receives the work.**

## References

- Google Cloud, [“Sabre shapes the future of travel with Google Cloud AI and
  agentic AI”](https://cloud.google.com/customers/sabre), accessed 2026-11-29.
- Anthropic, [“Scaling Managed Agents: Decoupling the brain from the
  hands”](https://www.anthropic.com/research/managed-agents), published
  2026-04-08; accessed 2026-11-29.
- Cloudflare, [“Harness”](https://developers.cloudflare.com/agents/concepts/harness/),
  last updated 2026-11-10; accessed 2026-11-29.
- OpenAI API documentation, [“Agents API architecture”](https://developers.openai.com/api/docs/guides/agents-api/architecture),
  accessed 2026-11-29.
