# Why Do This?

Since we have a messaging protocol we want to make sure that there is a SSO or a Single Source of Truth regarding the definitions of the message layouts. This means our documentation and our messages.h file should be exactly the same provided we run the generate_messages.py scripts

# What does the future hold

There is a very good chance that this folder or some sort of shared folder will be spun off into its own repo that Docs, Node, and Manager all reference as each of those needs a reference to the message's layout. To follow the Single Source of Truth reasoning.