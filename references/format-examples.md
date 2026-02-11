# Draw.io Format Examples Reference

## Table of Contents
1. [Mermaid Diagrams](#mermaid-diagrams)
2. [CSV Diagrams](#csv-diagrams)
3. [XML Diagrams](#xml-diagrams)

---

## Mermaid Diagrams

Mermaid is the **recommended default format** due to its reliability and broad support
for six major diagram types.

### Flowchart
```
graph TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Action 1]
    B -->|No| D[Action 2]
    C --> E[End]
    D --> E
```

### Sequence Diagram
```
sequenceDiagram
    participant User
    participant Server
    participant Database

    User->>Server: Login Request
    Server->>Database: Validate Credentials
    Database-->>Server: User Data
    Server-->>User: JWT Token
```

### Class Diagram
```
classDiagram
    class Animal {
        +String name
        +int age
        +makeSound()
    }
    class Dog {
        +fetch()
    }
    class Cat {
        +purr()
    }
    Animal <|-- Dog
    Animal <|-- Cat
```

### State Diagram
```
stateDiagram-v2
    [*] --> Pending
    Pending --> Confirmed : approve
    Pending --> Rejected : reject
    Confirmed --> Shipped : ship
    Shipped --> Delivered : deliver
    Delivered --> [*]
    Rejected --> [*]
```

### Entity Relationship Diagram
```
erDiagram
    USER ||--o{ POST : writes
    USER ||--o{ COMMENT : makes
    POST ||--o{ COMMENT : has
    USER {
        int id PK
        string name
        string email
    }
    POST {
        int id PK
        string title
        text content
        int user_id FK
    }
    COMMENT {
        int id PK
        text body
        int post_id FK
        int user_id FK
    }
```

### Gantt Chart
```
gantt
    title Project Timeline
    dateFormat YYYY-MM-DD
    section Planning
    Requirements     :a1, 2024-01-01, 14d
    Design           :a2, after a1, 10d
    section Development
    Backend          :b1, after a2, 21d
    Frontend         :b2, after a2, 21d
    section Testing
    QA               :c1, after b1, 14d
    UAT              :c2, after c1, 7d
```

---

## CSV Diagrams

CSV format is ideal for hierarchical data like org charts and entity relationships.

### Org Chart
```
## Org Chart
# label: %name%<br><i style="color:gray;">%title%</i>
# style: rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;
# connect: {"from":"manager","to":"name","invert":true,"style":"curved=1;endArrow=blockThin;endFill=1;"}
# layout: auto
# nodespacing: 40
# levelspacing: 60
name,title,manager
Alice Johnson,CEO,
Bob Smith,CTO,Alice Johnson
Carol Williams,CFO,Alice Johnson
Dave Brown,Lead Engineer,Bob Smith
Eve Davis,Senior Engineer,Bob Smith
Frank Miller,Accountant,Carol Williams
```

### Entity/Service Diagram
```
## Entity Diagram
# label: %name%
# style: shape=rectangle;rounded=1;whiteSpace=wrap;html=1;
# connect: {"from":"connects_to","to":"name","style":"endArrow=classic;"}
# layout: horizontalflow
name,type,connects_to
API Gateway,service,Auth Service
Auth Service,service,User Database
User Database,database,
API Gateway,service,Product Service
Product Service,service,Product Database
Product Database,database,
```

### CSV Directive Reference

| Directive | Purpose | Example |
|-----------|---------|---------|
| `# label:` | Node label template using `%column%` | `# label: %name%<br>%role%` |
| `# style:` | Default mxGraph style for nodes | `# style: rounded=1;fillColor=#dae8fc;` |
| `# connect:` | Connection definition (JSON) | `# connect: {"from":"parent","to":"name","invert":true}` |
| `# layout:` | Auto layout algorithm | `# layout: auto` |
| `# nodespacing:` | Pixels between nodes | `# nodespacing: 40` |
| `# levelspacing:` | Pixels between hierarchy levels | `# levelspacing: 60` |
| `# width:` | Node width | `# width: 200` |

---

## XML Diagrams

XML (mxGraph native format) provides maximum control over styling and positioning.

### Basic Shapes with Connection
```xml
<mxGraphModel>
  <root>
    <mxCell id="0"/>
    <mxCell id="1" parent="0"/>
    <mxCell id="2" value="Hello World" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;"
            vertex="1" parent="1">
      <mxGeometry x="100" y="100" width="120" height="60" as="geometry"/>
    </mxCell>
    <mxCell id="3" value="Another Box" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;"
            vertex="1" parent="1">
      <mxGeometry x="280" y="100" width="120" height="60" as="geometry"/>
    </mxCell>
    <mxCell id="4" style="endArrow=classic;html=1;" edge="1" parent="1" source="2" target="3">
      <mxGeometry relative="1" as="geometry"/>
    </mxCell>
  </root>
</mxGraphModel>
```

### Common Style Properties

| Property | Values | Description |
|----------|--------|-------------|
| `rounded` | `0` or `1` | Rounded corners |
| `fillColor` | Hex color | Background fill |
| `strokeColor` | Hex color | Border color |
| `fontColor` | Hex color | Text color |
| `fontSize` | Number | Font size in pt |
| `shape` | `rectangle`, `ellipse`, `cylinder`, `cloud`, `hexagon`, etc. | Shape type |
| `whiteSpace` | `wrap` | Enable text wrapping |
| `html` | `1` | Enable HTML labels |
| `dashed` | `0` or `1` | Dashed border |
| `endArrow` | `classic`, `block`, `open`, `none` | Arrow head style |

### Color Palette (draw.io defaults)

| Color | Hex | Usage |
|-------|-----|-------|
| Green | `#d5e8d4` fill, `#82b366` stroke | Success, positive |
| Blue | `#dae8fc` fill, `#6c8ebf` stroke | Info, primary |
| Orange | `#ffe6cc` fill, `#d6b656` stroke | Warning, attention |
| Red | `#f8cecc` fill, `#b85450` stroke | Error, critical |
| Purple | `#e1d5e7` fill, `#9673a6` stroke | Special, accent |
| Yellow | `#fff2cc` fill, `#d6b656` stroke | Highlight, note |
| Gray | `#f5f5f5` fill, `#666666` stroke | Neutral, disabled |
