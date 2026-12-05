\# Comparison of 20 OSINT Tools



\## 1. Phone Number OSINT Tools



| No. |		 Tool |					 Main Purpose 					| Type |



| 1 	|	 SearchPhone |			 Phone-number lookup research 			| Script |

| 2 	|	 X-osint | 					Phone and social OSINT 				| Script |

| 3	 |	 PhoneInfoga |		 		Phone-number reconnaissance			 | OSINT tool |

| 4	 | 	Twilio Lookup |		 		Phone-number validation and metadata		 | API |

| 5	 | 	Numverify 				 Number validation and carrier information	 | API |

| 6	 | 	Google libphonenumber		 | Number parsing and validation			 | Library |

| 7	 | 	Python phonenumbers |		 Number validation and metadata 			| Python library |

| 8	 |	 libPhoneNumber-iOS |		 Phone-number processing for iOS		 | Library |

| 9	 |	 libphonenumber-for-php 	| Phone-number processing for PHP		 | Library |

| 10	 |	 PhoneNumberKit 			| Phone-number processing for Swift		 | Library |

&#x09;

\## 2. Username and People OSINT Tools



| No. | 		Tool |				 Main Purpose 									| Type |

|---|---|---|---|

| 11 |			Sherlock			 | Username search across websites 						| OSINT tool |

| 12 |			 Maigret 			| Username search and profile discovery 					| OSINT tool |

| 13 |			 WhatsMyName	 | Username enumeration								 | OSINT tool |

| 14 |			 Blackbird		 | Username search 									| OSINT tool |

| 15 |			 Snoop			 | Username search 									| OSINT tool |

| 16 |			 Holehe			 | Checks email registration presence on supported services 	| OSINT tool |

| 17 | 		GHunt			 | Publicly available Google-account-related OSINT 			| OSINT tool |

| 18 | 		SpiderFoot		 | Automated OSINT reconnaissance 						| Framework |

| 19 |			 Maltego			 | Link analysis and relationship visualization 					| Platform |

| 20 |			 intl-tel-input		 | Phone-number input formatting and validation interface		 | JavaScript library |



\## 3. Selected Tools for Implementation



\### Python phonenumbers

Selected because it provides local phone-number parsing, validation, formatting, country/region descriptions, carrier metadata, and time-zone information.



\### Maigret

Selected because it supports username searches across many websites and can export structured JSON results.



\## 4. Comparison Summary



The tools differ in functionality, implementation type, data sources, and output.



\- Phone-number libraries primarily parse and validate number formats.

\- Phone lookup APIs may provide additional metadata depending on their service and subscription.

\- Username enumeration tools search supported websites for possible profile matches.

\- Frameworks such as SpiderFoot automate broader OSINT collection.

\- Platforms such as Maltego support link analysis and visualization.



Not all tools are independent intelligence sources. Some are libraries, APIs, interfaces, or analysis platforms.



\## 5. Implementation Status



| Tool | Project Status |

|---|---|

| Python phonenumbers | Integrated and tested |

| Maigret | Integrated and tested |

| Other 18 tools | Researched; not integrated |



\## 6. Important Limitations



Results depend on data availability, website accessibility, API permissions, rate limits, and the accuracy of external sources.



A possible username match does not establish identity. Phone-number validation does not establish subscriber ownership.



