import { motion } from 'framer-motion';

function AdminDashboard() {
  return (
    <div className="min-h-screen bg-black p-8">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
      >
        <div className="flex items-center justify-between mb-12">
          <div>
            <h1 className="text-3xl font-bold text-white mb-1">BookMyDoctor</h1>
            <p className="text-gray-500">Admin Dashboard</p>
          </div>
          <button className="px-4 py-2 border border-gray-700 text-white rounded hover:bg-gray-900 transition-colors">
            Logout
          </button>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          {[
            { label: 'Total Doctors', value: '25' },
            { label: 'Total Patients', value: '1,250' },
            { label: 'Appointments', value: '3,500' },
            { label: 'Revenue', value: '$50K' },
          ].map((stat, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.4, delay: index * 0.05 }}
            >
              <div className="border border-gray-900 p-6 rounded hover:border-gray-700 transition-colors">
                <div className="text-4xl font-bold text-white mb-2">
                  {stat.value}
                </div>
                <div className="text-sm text-gray-500 uppercase tracking-wider">
                  {stat.label}
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        {/* Recent Activity */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.3 }}
        >
          <div className="border border-gray-900 rounded">
            <div className="p-6 border-b border-gray-900">
              <h2 className="text-xl font-semibold text-white">Recent Activity</h2>
              <p className="text-gray-500 text-sm mt-1">Latest system events</p>
            </div>
            <div className="p-6">
              <div className="space-y-4">
                {[1, 2, 3, 4, 5].map((item) => (
                  <div key={item} className="flex items-center justify-between p-4 bg-gray-900 rounded hover:bg-gray-800 transition-colors">
                    <div>
                      <div className="text-white font-medium">New doctor registered</div>
                      <div className="text-sm text-gray-500">Dr. John Smith - Cardiology</div>
                    </div>
                    <div className="text-sm text-gray-500">2 hours ago</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </div>
  );
}

export default AdminDashboard;
