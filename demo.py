import components as c

#Create input switches as our starting point
# Instead of using 0 and 1, i am using boolean values for the input switches
switch1 = c.Switch(False)
switch2 = c.Switch(True)

# Create an AND gate and connect the switches to it
and_gate1 = c.AndGate()

and_gate1.input_a = switch1
and_gate1.input_b = switch2

# Print the output of the AND gate
and_gate1_output = and_gate1.get_output()
print(and_gate1_output)


